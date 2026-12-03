// Synthetic lifecycle input only: this program never opens a proc target.
#include "hids/context/authority.hpp"
#include "hids/context/client.hpp"
#include "hids/context/sampler.hpp"
#include <algorithm>
#include <iostream>
#include <vector>
#include <unistd.h>
namespace {
struct SyntheticTarget final:hids::context::Target {
 hids::context::Reading stat() override {
  std::string text="17 (synthetic) S";for(int i=4;i<22;++i)text+=" 0";return {text+" 10 0\n",0};
 }
 hids::context::Reading status() override{return {"Uid: 1000 1000 1000 1000\n",0};}
 hids::context::Reading executable() override{return {"/synthetic-only",0};}
};
struct SyntheticIo final:hids::context::SamplerIo {
 std::uint64_t now() override{return hids::context::monotonic_ns();}
 std::string utc() override{return hids::pilot::utc_now();}
 long frequency() override{return 100;}
 std::unique_ptr<hids::context::Target> open(int) override{return std::make_unique<SyntheticTarget>();}
};
}
int main(int argc,char** argv){
 try{
  using namespace hids;using context::Json;const auto cfg=context::trusted("/run/hids/context/producer.json");
  const auto& s=cfg.at("source");
  if(argc==2&&(std::string_view(argv[1])=="--authority-only"||std::string_view(argv[1])=="--authority-watch")){
   auto check=[&]{context::authority(s,cfg.at("reader_uid").get<unsigned>(),cfg.at("backend_uid").get<unsigned>());};
   check();std::cout<<"authorized"<<std::endl;
   if(std::string_view(argv[1])=="--authority-watch"){char next{};if(!std::cin.get(next))return 2;check();}
   return 0;
  }
  if(argc==2&&std::string_view(argv[1])=="--benchmark"){
   auto grant=[&]{context::authority(s,cfg.at("reader_uid").get<unsigned>(),cfg.at("backend_uid").get<unsigned>());};
   grant();pilot::timestamp_valid("2000-01-01T00:00:00.000000Z");
   std::vector<std::uint64_t> times;Json counts=Json::object();SyntheticIo io;
   for(unsigned i=0;i<20;++i){const auto begin=context::monotonic_ns();grant();times.push_back(context::monotonic_ns()-begin);}
   std::sort(times.begin(),times.end());Json output={{"synthetic_only",true},{"authority_ns",{{"median",times[10]},{"max",times.back()}}}};times.clear();
   for(unsigned i=0;i<10;++i){
    const auto begin=context::monotonic_ns();
    const Json req={{"protocol_version",1},{"contract_version",context::version},{"message_type","request"},
     {"sample_id","66666666-6666-4666-8666-666666666666"},{"source",s},
     {"cause",{{"event_id","77777777-7777-4777-8777-777777777777"},{"pid",17},{"tid",19},{"action","exec"}}},
     {"queued_ns",std::to_string(begin)},{"clock","CLOCK_MONOTONIC"}};
    const auto out=context::sample(req,s,"live",io,grant);const auto key=out.at("outcome").get<std::string>();
    counts[key]=counts.value(key,0U)+1;times.push_back(context::monotonic_ns()-begin);
   }
   std::sort(times.begin(),times.end());output["sample_call_ns"]={{"median",times[5]},{"max",times.back()}};output["outcomes"]=counts;
   std::cout<<output.dump()<<'\n';return 0;
  }
  if(argc!=1)return 2;
  const Json lifecycle={{"adapter","linux.cn_proc"},{"profile","linux.cn_proc.lifecycle/1"},
   {"mode","live"},{"source_id",s.at("source_id")},{"activation_id",s.at("lifecycle_activation_id")},{"boot_id",s.at("boot_id")}};
  context::Emitter emitter;emitter.initialize(lifecycle);emitter.tick();
  const Json event={{"event_id","77777777-7777-4777-8777-777777777777"},
   {"native",{{"tgid",17},{"tid",19}}},{"normalized",{{"event",{{"action","exec"}}}}}};
  emitter.observe(event);emitter.tick();
  char done{};return ::read(STDIN_FILENO,&done,1)==1?0:1;
 }catch(...){return 2;}
}
