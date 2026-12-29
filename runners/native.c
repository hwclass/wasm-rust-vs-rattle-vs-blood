// Same C source, linked separately to each runtime's wasm.h implementation.
// The host emits one line per request. stdout is flushed outside timed regions.
#define _POSIX_C_SOURCE 200809L
#include <wasm.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <time.h>
#include <stdint.h>

#define REQUIRE(ok,msg) do { if (!(ok)) { fprintf(stderr,"%s\n",msg); exit(2); } } while(0)
static double now(void) {
    struct timespec t;
    REQUIRE(!clock_gettime(CLOCK_MONOTONIC,&t),"clock failure");
    return t.tv_sec*1000.0 + t.tv_nsec/1e6;
}
static wasm_trap_t *panic_import(const wasm_val_vec_t *args, wasm_val_vec_t *out) {
    (void)args; (void)out;
    fputs("rattle.panic called\n",stderr);
    exit(3);
}
static int named(const wasm_name_t *s, const char *wanted) {
    return s->size==strlen(wanted) && !memcmp(s->data,wanted,s->size);
}
static wasm_func_t *pixel, *row, *frame, *ctors;
static inline int invoke(wasm_func_t *fn,int count,int a,int b,int c) {
    wasm_val_t values[]={WASM_I32_VAL(a),WASM_I32_VAL(b),WASM_I32_VAL(c)};
    wasm_val_t result=WASM_I32_VAL(0);
    wasm_val_vec_t args={(size_t)count,values}, results={1,&result};
    REQUIRE(!wasm_func_call(fn,&args,&results),"wasm call trapped");
    return result.of.i32;
}
static int image(int path, int limit) {
    if (path==0) return invoke(frame,1,limit,0,0);
    int total=0;
    for(int y=0;y<160;y++){
        if(path==1) total+=invoke(row,2,y,limit,0);
        else for(int x=0;x<256;x++) total+=invoke(pixel,3,x,y,limit);
    }
    return total;
}
static void check(int limit) {
    int total=0;
    for(int y=0;y<160;y++){
        int sum=0;
        for(int x=0;x<256;x++){
            int a=0,b=0,n=0;
            while(n<limit && a*a+b*b<=67108864) {
                int next=(a*a-b*b)/4096+52*x-9216;
                b=a*b/2048+52*y-4160;
                a=next; n++;
            }
            REQUIRE(invoke(pixel,3,x,y,limit)==n,"pixel mismatch");
            sum+=n;
        }
        REQUIRE(invoke(row,2,y,limit,0)==sum,"row mismatch");
        total+=sum;
    }
    REQUIRE(image(0,limit)==total && total==(limit==8?202595:1099422),"frame mismatch");
}
int main(int argc,char **argv) {
    REQUIRE(argc==3,"usage: runner module.wasm cold|warm|check");
    FILE *f=fopen(argv[1],"rb");
    REQUIRE(f && !fseek(f,0,SEEK_END),"cannot read module");
    long len=ftell(f);
    REQUIRE(len>0 && len<10485760,"invalid module size");
    rewind(f);
    wasm_byte_vec_t bytes;
    wasm_byte_vec_new_uninitialized(&bytes,len);
    REQUIRE(fread(bytes.data,1,len,f)==(size_t)len,"short read");
    fclose(f);
    double start=now();
    wasm_engine_t *engine=wasm_engine_new();
    REQUIRE(engine,"engine creation failed");
    wasm_store_t *store=wasm_store_new(engine);
    REQUIRE(store,"store creation failed");
    double ready=now();
    wasm_module_t *module=wasm_module_new(store,&bytes);
    REQUIRE(module,"compilation failed");
    double compiled=now();
    wasm_importtype_vec_t imports;
    wasm_module_imports(module,&imports);
    wasm_extern_t *items[1];
    wasm_extern_vec_t provided={imports.size,items};
    wasm_func_t *handler=NULL;
    if(imports.size){
        REQUIRE(imports.size==1 && named(wasm_importtype_module(imports.data[0]),"rattle")
            && named(wasm_importtype_name(imports.data[0]),"panic"),"unexpected import");
        wasm_functype_t *signature=wasm_functype_new_2_0(wasm_valtype_new_i32(),wasm_valtype_new_i32());
        handler=wasm_func_new(store,signature,panic_import);
        wasm_functype_delete(signature);
        REQUIRE(handler,"panic handler creation failed");
        items[0]=wasm_func_as_extern(handler);
    }
    wasm_trap_t *trap=NULL;
    wasm_instance_t *inst=wasm_instance_new(store,module,&provided,&trap);
    REQUIRE(inst && !trap,"instantiation failed");
    wasm_exporttype_vec_t names;
    wasm_extern_vec_t exports;
    wasm_module_exports(module,&names);
    wasm_instance_exports(inst,&exports);
    REQUIRE(names.size==exports.size,"invalid exports");
    for(size_t i=0;i<names.size;i++){
        const wasm_name_t *name=wasm_exporttype_name(names.data[i]);
        if(named(name,"pixel")) pixel=wasm_extern_as_func(exports.data[i]);
        if(named(name,"row")) row=wasm_extern_as_func(exports.data[i]);
        if(named(name,"frame")) frame=wasm_extern_as_func(exports.data[i]);
        if(named(name,"__wasm_call_ctors")) ctors=wasm_extern_as_func(exports.data[i]);
    }
    REQUIRE(frame && row && pixel,"missing exports");
    if(ctors){
        wasm_val_vec_t empty={0,NULL};
        REQUIRE(!wasm_func_call(ctors,&empty,&empty),"constructor failed");
    }
    double loaded=now();
    int first=image(0,96);
    double done=now();
    REQUIRE(first==1099422,"bad initial frame");
    printf("%d %.9f %.9f %.9f %.9f\n",first,ready-start,compiled-ready,loaded-compiled,done-loaded);
    fflush(stdout);
    if(!strcmp(argv[2],"check")) {
        check(8); check(96); puts("OK");
    } else if(!strcmp(argv[2],"warm")){
        int path,limit,batch;
        while(scanf("%d%d%d",&path,&limit,&batch)==3){
            REQUIRE(path>=0 && path<=2 && (limit==8 || limit==96) && batch>=1 && batch<=100,"invalid request");
            int sum=0;
            double t=now();
            for(int i=0;i<batch;i++) sum+=image(path,limit);
            double elapsed=now()-t;
            printf("%d %.9f\n",sum,elapsed/batch);
            fflush(stdout);
        }
    }
    wasm_extern_vec_delete(&exports);
    wasm_exporttype_vec_delete(&names);
    wasm_instance_delete(inst);
    if(handler) wasm_func_delete(handler);
    wasm_importtype_vec_delete(&imports);
    wasm_module_delete(module);
    wasm_byte_vec_delete(&bytes);
    wasm_store_delete(store);
    wasm_engine_delete(engine);
    return 0;
}
