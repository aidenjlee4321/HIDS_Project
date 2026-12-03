#include "hids/context/sampler.hpp"
#include <iostream>
#include <cerrno>
#include <sstream>
#include <vector>
using namespace hids::context;
namespace {
void need(bool v){if(!v)throw std::runtime_error("fixture_failed");}
std::string stat_text(int tick=10){std::string s="17 (a ) b\n c) S";for(int i=4;i<22;++i)s+=" 0";return s+=" "+std::to_string(tick)+" 0\n";}
// Preserve the preceding stream implementation as a differential oracle for
// this performance-only parser change. These fixtures never open procfs.
std::uint64_t reference_ticks(std::string_view raw,int pid){
 const auto left=raw.find(" ("),right=raw.rfind(") ");
 need(left!=raw.npos&&right!=raw.npos&&right>left&&decimal(Json(std::string(raw.substr(0,left))))==static_cast<unsigned>(pid));
 std::istringstream fields(std::string(raw.substr(right+2)));std::string value;
 for(int i=3;i<=22;++i)need(static_cast<bool>(fields>>value));
 return decimal(Json(value));
}
std::array<std::uint32_t,2> reference_uids(std::string_view raw){
 std::istringstream lines{std::string(raw)};std::string line;unsigned seen=0;std::array<std::uint32_t,2> values{};
 while(std::getline(lines,line))if(line.starts_with("Uid:")){
  need(++seen==1);std::istringstream row(line.substr(4));std::string word;
  for(unsigned i=0;i<4;++i){need(static_cast<bool>(row>>word));const auto value=decimal(Json(word));need(value<=UINT32_MAX);if(i<2)values[i]=static_cast<std::uint32_t>(value);}
  need(!(row>>word));
 }
 need(seen==1);return values;
}
template<class A,class B>void equivalent(A reference,B current){
 bool old_ok=false,new_ok=false;
 decltype(reference()) old_value{},new_value{};
 try{old_value=reference();old_ok=true;}catch(...){}
 try{new_value=current();new_ok=true;}catch(...){}
 need(old_ok==new_ok&&(!old_ok||old_value==new_value));
}
struct Fixture:Target {
 int mode=0,stats=0,statuses=0,exes=0;
 explicit Fixture(int m):mode(m){}
 Reading stat() override{return mode==3?Reading{{},ENOENT}:Reading{stat_text(mode==1&&stats++?11:10),0};}
 Reading status() override {return {"Name:\tfixture\nUid:\t1000 "+std::to_string(mode==5&&statuses++?1001:1000)+" 1000 1000\n",0};}
 Reading executable() override {if(mode==2)return {{},EACCES};return {mode==4&&exes++?"/second":"/first",0};}
};
struct Io:SamplerIo {
 int mode=0;std::uint64_t clock=1000000001,step=1;unsigned opens=0;
 std::uint64_t now() override {const auto value=clock;clock+=step;return value;}
 std::string utc() override{return "2026-12-01T10:00:00.000001Z";}
 long frequency() override{return 100;}
 std::unique_ptr<Target> open(int pid) override{need(pid==17);++opens;return std::make_unique<Fixture>(mode);}
};
}
int main(){try{
 const Json source={{"adapter","linux.procfs"},{"profile",profile},{"mode","synthetic"},
  {"source_id","11111111-1111-4111-8111-111111111111"},{"activation_id","22222222-2222-4222-8222-222222222222"},
  {"lifecycle_activation_id","33333333-3333-4333-8333-333333333333"},{"boot_id","44444444-4444-4444-8444-444444444444"},{"generation","55555555-5555-4555-8555-555555555555"}};
 const Json req={{"protocol_version",1},{"contract_version",version},{"message_type","request"},
  {"sample_id","66666666-6666-4666-8666-666666666666"},{"source",source},
  {"cause",{{"event_id","77777777-7777-4777-8777-777777777777"},{"pid",17},{"tid",19},{"action","exec"}}},
  {"queued_ns","1000000000"},{"clock","CLOCK_MONOTONIC"}};
 unsigned checks=0;
 for(int m=0;m<=5;++m){Io io;io.mode=m;auto out=hids::context::sample(req,source,"synthetic",io,[]{});
  need(out["historical_event_association"]=="unverified");
  if(m==0)need(out["outcome"]=="sampled"&&executable_bytes(out["fields"]["executable"]["value"])=="/first");
  if(m==1||m==4||m==5)need(out["outcome"]=="changed"&&out["fields"]["real_uid"]["value"].is_null());
  if(m==2)need(out["outcome"]=="sampled"&&out["fields"]["executable"]["state"]=="denied"&&out["fields"]["real_uid"]["value"]==1000);
  if(m==3)need(out["outcome"]=="unavailable");
  ++checks;
 }
 {Io io;io.clock=1250000001;need(hids::context::sample(req,source,"synthetic",io,[]{})["outcome"]=="skipped_age"&&io.opens==0);++checks;}
 {Io io;io.step=10000000;need(hids::context::sample(req,source,"synthetic",io,[]{})["outcome"]=="budget");++checks;}
 {Io io;int calls=0;bool refused=false;try{hids::context::sample(req,source,"synthetic",io,[&]{if(++calls==3)throw hids::pilot::Invalid();});}catch(...){refused=true;}need(refused);++checks;}
 need(start_ticks(stat_text(),17)==10);++checks;
 for(const auto& bad:{"", "Uid: 1 2 3\n", "Uid: 1 2 3 4 5\n", "Uid: 4294967296 2 3 4\n", "Uid: 1 2 3 4\nUid: 1 2 3 4\n"}){
  bool refused=false;try{uid_values(bad);}catch(...){refused=true;}need(refused);++checks;
 }
 const std::vector<std::string> words={"0","1","01","-1","4294967295","4294967296","18446744073709551615","18446744073709551616","","word"};
 for(char space:std::string(" \t\n\r\v\f"))for(const auto& word:words){
  std::string text="17 (odd ) comm\n) S";for(int i=4;i<22;++i)text+=space+std::string("0");text+=space+word+space+"0";
  equivalent([&]{return reference_ticks(text,17);},[&]{return start_ticks(text,17);});++checks;
  for(unsigned field=0;field<4;++field){
   std::string status="Name:\tignored\nUid:";
   for(unsigned i=0;i<4;++i)status+=space+(i==field?word:std::string("1"));
   status+="\r\nOther:\tignored\n";
   equivalent([&]{return reference_uids(status);},[&]{return uid_values(status);});++checks;
  }
 }
 for(const auto& text:{std::string(""),std::string("Uid: 1 2 3 4\nUid: 1 2 3 4\n"),std::string("Uid: 1 2 3 4\0",13),std::string("Name: \xff\nUid: 1 2 3 4")}){
  equivalent([&]{return reference_uids(text);},[&]{return uid_values(text);});++checks;
 }
 std::cout<<"{\"checks\":"<<checks<<",\"synthetic_only\":true}\n";return 0;
 }catch(...){return 1;}}
