#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <algorithm>
#include <vector>
#include <cstdio>
#include <chrono>
using namespace std;
using tex=id<MTLTexture>;
using PSO=id<MTLRenderPipelineState>;
using enc=id<MTLRenderCommandEncoder>;
using namespace chrono;
struct Params { float p[13][4]; };
int main(int argc,char **argv){
 @autoreleasepool{
    if(argc!=7)return 1;
    bool intro=!strcmp(argv[1],"intro");
    if(!intro && strcmp(argv[1],"action"))return 1;
    bool motion=!strcmp(argv[6],"shutter");
    bool vert=atoi(argv[2])<0;
    int w=abs(atoi(argv[2])),h=vert?w*16/9:w*9/16,ms=atoi(argv[3]),start=atoi(argv[4]),stop=atoi(argv[5]);
    if(w<128 || w>4096 || (ms!=1 && ms!=4) || start<0 || stop<=start)return 1;
    id<MTLDevice> dev=MTLCreateSystemDefaultDevice(); if(!dev){fprintf(stderr,"Need Metal\n");return 2;}
    auto q=[dev newCommandQueue];NSError *err=nil;
    NSString* src=[NSString stringWithContentsOfFile:(intro?@"intro.metal":@"action.metal") encoding:NSUTF8StringEncoding error:&err];
    id<MTLLibrary> lib=[dev newLibraryWithSource:src options:nil error:&err];
    if(!lib){NSLog(@"%@",err);return 3;}
    MTLPixelFormat hdr=MTLPixelFormatRGBA16Float,dp=MTLPixelFormatDepth32Float,fmt=MTLPixelFormatRGBA8Unorm;
    auto make=[&](int W,int H,MTLPixelFormat f,int samples,bool cpu=false,int mips=1,bool array=false){
        auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:f width:W height:H mipmapped:mips>1];
        d.mipmapLevelCount=mips;
        if(samples>1){d.sampleCount=samples;d.textureType=MTLTextureType2DMultisample;}
        if(array){d.textureType=MTLTextureType2DArray;d.arrayLength=intro?12:8;}
        d.storageMode=cpu?MTLStorageModeShared:MTLStorageModePrivate;
        d.usage=array?MTLTextureUsageShaderRead:(MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead);
        return [dev newTextureWithDescriptor:d];
    };
    auto pipe=[&](NSString *vs,NSString *fs,MTLPixelFormat f,int samples,bool depth,bool add){
        MTLRenderPipelineDescriptor*d=[MTLRenderPipelineDescriptor new];
        d.vertexFunction=[lib newFunctionWithName:vs];
        if(fs){d.fragmentFunction=[lib newFunctionWithName:fs];d.colorAttachments[0].pixelFormat=f;}
        if(depth)d.depthAttachmentPixelFormat=dp;
        d.rasterSampleCount=samples;
        if(add){auto a=d.colorAttachments[0];a.blendingEnabled=YES;a.sourceRGBBlendFactor=MTLBlendFactorOne;a.destinationRGBBlendFactor=MTLBlendFactorOne;a.writeMask=MTLColorWriteMaskRed|MTLColorWriteMaskGreen|MTLColorWriteMaskBlue;}
        NSError*e=nil;auto ps=[dev newRenderPipelineStateWithDescriptor:d error:&e]; if(!ps){NSLog(@"%@",e);exit(4);}return ps;
    };
    PSO shadow=pipe(@"shadow_v",nil,hdr,1,true,false),obj=pipe(@"model_v",@"pbr",hdr,ms,true,false),fx=pipe(@"spark_v",@"spark_f",hdr,ms,true,true),final=pipe(@"fs_v",@"grade",fmt,1,false,false);
    auto ztest=[&](bool write){
        auto d=[MTLDepthStencilDescriptor new];d.depthCompareFunction=MTLCompareFunctionLess;d.depthWriteEnabled=write;return [dev newDepthStencilStateWithDescriptor:d];};
    auto rw=ztest(true),ro=ztest(false);
    int sz=w<1100?1536:3072;
    tex sh=make(sz,sz,dp,1),z=make(w,h,dp,ms),main=make(w,h,hdr,1,false,7),multi=ms==1?nil:make(w,h,hdr,ms),out=make(w,h,fmt,1,true);
    auto read=[&](NSString*p){auto d=[NSData dataWithContentsOfFile:p];if(!d){NSLog(@"missing %@",p);exit(6);}return d;};
    NSMutableData *geom=[read(@"mesh.bin") mutableCopy];[geom appendData:read(@"cord.bin")];int mainCount=int(geom.length/32);
    int firstArrow=0,numArrow=0,intact=mainCount;
    if(!intro){
        NSDictionary *meta=[NSJSONSerialization JSONObjectWithData:read(@"mesh.json") options:0 error:&err];
        NSDictionary *arrows=meta[@"groups"][@"12"];
        firstArrow=[arrows[@"first_vertex"] intValue];
        numArrow=3*[arrows[@"triangles"] intValue];
        if(numArrow<3 || firstArrow<0 || firstArrow+numArrow>mainCount)return 6;
        [geom appendData:read(@"target.bin")];
        intact=int(geom.length/32);
        [geom appendData:read(@"shards.bin")];
    }
    auto piv=read(intro?@"edge.bin":@"pivot.bin");
    auto pivbuf=[dev newBufferWithBytes:piv.bytes length:piv.length options:MTLResourceStorageModeShared];
    int count=int(geom.length/32);auto vb=[dev newBufferWithBytes:geom.bytes length:geom.length options:MTLResourceStorageModeShared];
    tex alt=make(w,h,fmt,1,true);
    NSString *path=[NSString stringWithFormat:@"%@%@%@.bin",intro?@"intro-":@"",vert?@"vertical":@"wide",motion?@"-motion":@""];
    auto seq=read(path);
    auto frames=(const Params*)seq.bytes;
    if(stop>seq.length/sizeof(Params)/(motion?5:1))return 7;
    auto typ=read(intro?(vert?@"post-v.bin":@"post-h.bin"):@"titles.bin");
    int tw=intro?(vert?1440:2560):1920,th=intro?(vert?2560:1440):512;
    int stride=tw*(intro?4:1),layers=intro?12:8;
    if(typ.length!=stride*th*layers)return 6;
    tex fonts=make(tw,th,intro?MTLPixelFormatRGBA8Unorm:MTLPixelFormatR8Unorm,1,true,1,true);
    for(int j=0;j<layers;j++)[fonts replaceRegion:MTLRegionMake2D(0,0,tw,th) mipmapLevel:0 slice:j withBytes:(char*)typ.bytes+stride*th*j bytesPerRow:stride bytesPerImage:stride*th];
    vector<unsigned char> buffer(w*h*4);
    auto now=steady_clock::now();
    for(int i=start;i<stop;i++)@autoreleasepool{
        if(i<0||(i+1)*sizeof(Params)>seq.length)return 7;
        int num=motion?int(frames[5*i].p[11][1]):1;
        if(num<1 || num>5)return 7;
        auto cm=[q commandBuffer];
        for(int j=0;j<num;j++){
        const Params &p=frames[motion?5*i+j:i];float t=p.p[0][3];
        auto setup=[&](MTLRenderPassDescriptor*desc,PSO pipeline){
            enc e=[cm renderCommandEncoderWithDescriptor:desc];
            [e setRenderPipelineState:pipeline];[e setVertexBytes:&p length:sizeof(p) atIndex:1];
            if(pipeline!=shadow)[e setFragmentBytes:&p length:sizeof(p) atIndex:1];
            if(pipeline==obj||pipeline==shadow){[e setVertexBuffer:vb offset:0 atIndex:0];[e setVertexBuffer:pivbuf offset:0 atIndex:2];}
            return e;
        };
        auto drawModel=[&](enc e){
            if(intro || t<20 || t>=25.5)[e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:mainCount];
            else {
                [e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:firstArrow vertexCount:numArrow];
                if(t>=21.8&&t<23.5)[e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:mainCount vertexCount:intact-mainCount];
                if(t>=23.5)[e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:intact vertexCount:count-intact];
            }
        };
        auto sd=[MTLRenderPassDescriptor renderPassDescriptor];sd.depthAttachment.texture=sh;sd.depthAttachment.loadAction=MTLLoadActionClear;sd.depthAttachment.storeAction=MTLStoreActionStore;sd.depthAttachment.clearDepth=1;
        enc a=setup(sd,shadow);[a setDepthStencilState:rw];[a setDepthBias:0.001 slopeScale:1.25 clamp:0.0015];drawModel(a);[a endEncoding];
        auto md=[MTLRenderPassDescriptor renderPassDescriptor];
        auto col=md.colorAttachments[0];col.texture=ms>1?multi:main;col.loadAction=MTLLoadActionClear;col.clearColor=MTLClearColorMake(0,0,0,0);
        col.storeAction=ms>1?MTLStoreActionMultisampleResolve:MTLStoreActionStore;if(ms>1)col.resolveTexture=main;
        md.depthAttachment.texture=z;md.depthAttachment.loadAction=MTLLoadActionClear;md.depthAttachment.clearDepth=1;
        enc b=setup(md,obj);[b setDepthStencilState:rw];[b setFragmentTexture:sh atIndex:0];drawModel(b);
        if(!intro){[b setRenderPipelineState:fx];[b setDepthStencilState:ro];[b drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:6*6800];}[b endEncoding];
        auto gen=[cm blitCommandEncoder];[gen generateMipmapsForTexture:main];[gen endEncoding];
        auto fd=[MTLRenderPassDescriptor renderPassDescriptor];fd.colorAttachments[0].texture=out;fd.colorAttachments[0].storeAction=MTLStoreActionStore;
        enc c=setup(fd,final);[c setFragmentTexture:main atIndex:0];[c setFragmentTexture:fonts atIndex:1];[c setFragmentTexture:alt atIndex:2];[c drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[c endEncoding];
        if(j<num-1){tex tmp=out;out=alt;alt=tmp;}
        }
        [cm commit];[cm waitUntilCompleted];if(cm.error){NSLog(@"%@",cm.error);exit(8);}
        [out getBytes:buffer.data() bytesPerRow:w*4 fromRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0];
        if(fwrite(buffer.data(),1,buffer.size(),stdout)!=buffer.size())return 9;
        if(i%30==0||i==start)fprintf(stderr,"%d / %d   %.2f s\n",i,stop,duration<double>(steady_clock::now()-now).count());
    }
 }
}
