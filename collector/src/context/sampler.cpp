#include "hids/context/sampler.hpp"
#include <cerrno>
#include <fcntl.h>
#include <linux/magic.h>
#include <sys/statfs.h>
#include <unistd.h>
namespace hids::context {
namespace {
void need(bool b){if(!b)throw pilot::Invalid();}
std::uint64_t number(std::string_view s){return decimal(Json(std::string(s)));}
bool whitespace(char c){return c==' '||c=='\t'||c=='\n'||c=='\r'||c=='\v'||c=='\f';}
std::string_view token(std::string_view text,std::size_t& offset){
 while(offset<text.size()&&whitespace(text[offset]))++offset;
 const auto begin=offset;
 while(offset<text.size()&&!whitespace(text[offset]))++offset;
 need(offset>begin);return text.substr(begin,offset-begin);
}
struct Fd {
 int value;
 explicit Fd(int v):value(v){}
 ~Fd(){if(value>=0)::close(value);}
 Fd(const Fd&)=delete;Fd& operator=(const Fd&)=delete;
};
struct ProcTarget final:Target {
 Fd directory;
 explicit ProcTarget(int fd):directory(fd){}
 Reading read(const char* name,std::size_t cap){
  Fd file(::openat(directory.value,name,O_RDONLY|O_NOFOLLOW|O_CLOEXEC|O_NONBLOCK));
  if(file.value<0)return {{},errno};
  std::string raw(cap,'\0');std::size_t used=0;
  while(used<cap){
   const auto n=::read(file.value,raw.data()+used,cap-used);
   if(n<0)return {{},errno};
   if(n==0){raw.resize(used);return {raw,0};}
   used+=static_cast<std::size_t>(n);
  }
  return {{},EOVERFLOW}; // A full buffer is never a silently shortened value.
 }
 Reading stat() override{return read("stat",4096);}
 Reading status() override{return read("status",8192);}
 Reading executable() override {
  std::array<char,4096> raw{};const auto n=::readlinkat(directory.value,"exe",raw.data(),raw.size());
  if(n<0)return {{},errno};
  if(n==0||static_cast<std::size_t>(n)==raw.size())return {{},EOVERFLOW};
  return {std::string(raw.data(),static_cast<std::size_t>(n)),0};
 }
};
const char* state(int error){
 if(error==EACCES||error==EPERM)return "denied";
 if(error==ENOENT||error==ESRCH)return "exited";
 return "invalid";
}
struct Budget {};
struct AuthorityFault {};
}
std::uint64_t start_ticks(std::string_view raw,int pid){
 const auto left=raw.find(" ("),right=raw.rfind(") ");
 need(left!=raw.npos&&right!=raw.npos&&right>left&&number(raw.substr(0,left))==static_cast<unsigned>(pid));
 const auto fields=raw.substr(right+2);std::size_t offset=0;std::string_view value;
 // Field 3 is state; field 22 is starttime. Parentheses/newlines in comm do not shift it.
 for(int field=3;field<=22;++field)value=token(fields,offset);
 return number(value);
}
std::array<std::uint32_t,2> uid_values(std::string_view raw){
 unsigned seen=0;std::size_t begin=0;
 std::array<std::uint32_t,2> result{};
 while(begin<raw.size()){
  const auto end=raw.find('\n',begin);const auto line=raw.substr(begin,end==raw.npos?raw.size()-begin:end-begin);
  if(line.starts_with("Uid:")){
   need(++seen==1);std::size_t offset=4;
   for(unsigned i=0;i<4;++i){const auto value=number(token(line,offset));need(value<=UINT32_MAX);if(i<2)result[i]=static_cast<std::uint32_t>(value);}
   while(offset<line.size()&&whitespace(line[offset]))++offset;
   need(offset==line.size());
  }
  if(end==raw.npos)break;
  begin=end+1;
 }
 need(seen==1);return result;
}
std::uint64_t ProcIo::now(){return monotonic_ns();}
std::string ProcIo::utc(){return pilot::utc_now();}
long ProcIo::frequency(){return ::sysconf(_SC_CLK_TCK);}
std::unique_ptr<Target> ProcIo::open(int pid){
 Fd proc(::open("/proc",O_PATH|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));
 if(proc.value<0)throw pilot::Invalid();
 struct statfs fs{};need(::fstatfs(proc.value,&fs)==0&&fs.f_type==PROC_SUPER_MAGIC);
 const int target=::openat(proc.value,std::to_string(pid).c_str(),O_PATH|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC);
 if(target<0)return {};
 // Allocate before releasing FD ownership, including on allocation failure.
 Fd held(target);auto out=std::make_unique<ProcTarget>(-1);out->directory.value=held.value;held.value=-1;return out;
}
Json sample(const Json& req,const Json& expected,std::string_view mode,SamplerIo& io,const std::function<void()>& authority){
 request(req,expected,mode);need(static_cast<bool>(authority));authority();
 const auto begin=io.now(),queued=decimal(req["queued_ns"]);need(begin>=queued);
 Json result={{"protocol_version",1},{"contract_version",version},{"message_type","sample"},
  {"sample_id",req["sample_id"]},{"source",expected},{"cause",req["cause"]},
  {"timing",{{"queued_ns",req["queued_ns"]},{"begin_ns",std::to_string(begin)},{"end_ns",std::to_string(begin)},
   {"clock","CLOCK_MONOTONIC"},{"begin_at",io.utc()},{"end_at",nullptr}}},
  {"witness",{{"before_ticks",nullptr},{"after_ticks",nullptr},{"ticks_per_second",nullptr},{"consistency","unknown"}}},
  {"fields",{{"executable",{{"state","unavailable_identity"},{"value",nullptr}}},
   {"real_uid",{{"state","unavailable_identity"},{"value",nullptr}}},
   {"effective_uid",{{"state","unavailable_identity"},{"value",nullptr}}}}},
  {"outcome","unavailable"},{"historical_event_association","unverified"}};
 auto withhold=[&](const char* outcome,const char* reason){
  result["outcome"]=outcome;result["witness"]["consistency"]=std::string_view(outcome)=="changed"?"changed":"unknown";
  for(auto& field:result["fields"])field={{"state",reason},{"value",nullptr}};
 };
 auto check=[&](){try{authority();}catch(...){throw AuthorityFault();}const auto now=io.now();need(now>=begin);if(now-begin>budget_ns)throw Budget();};
 if(begin-queued>age_ns)withhold("skipped_age","skipped_age");
 else try{
  check();const auto hz=io.frequency();need(hz>0&&hz<=1000000);result["witness"]["ticks_per_second"]=hz;
  auto target=io.open(req["cause"]["pid"].get<int>());check();
  if(target){
   const auto first=target->stat();check();
   if(!first.error){
    const auto before=start_ticks(first.bytes,req["cause"]["pid"].get<int>());result["witness"]["before_ticks"]=std::to_string(before);
    const auto uid1=target->status();check();const auto exe1=target->executable();check();
    const auto uid2=target->status();check();const auto exe2=target->executable();check();
    const auto last=target->stat();check();
    if(!last.error){
     const auto after=start_ticks(last.bytes,req["cause"]["pid"].get<int>());result["witness"]["after_ticks"]=std::to_string(after);
     std::array<std::uint32_t,2> u1{},u2{};
     bool uid_ok=false;
     if(!uid1.error&&!uid2.error){u1=uid_values(uid1.bytes);u2=uid_values(uid2.bytes);uid_ok=true;}
     const bool exe_ok=!exe1.error&&!exe2.error;
     if(before!=after||(uid_ok&&u1!=u2)||(exe_ok&&exe1.bytes!=exe2.bytes))withhold("changed","changed");
     else {
      result["outcome"]="sampled";result["witness"]["consistency"]="consistent";
      result["fields"]["executable"]={{"state",exe_ok?"observed":state(exe1.error?exe1.error:exe2.error)},
       {"value",exe_ok?executable_value(exe1.bytes):Json(nullptr)}};
      for(unsigned i=0;i<2;++i)result["fields"][i==0?"real_uid":"effective_uid"]={
       {"state",uid_ok?"observed":state(uid1.error?uid1.error:uid2.error)},{"value",uid_ok?Json(u1[i]):Json(nullptr)}};
     }
    }
   }
  }
 }catch(const Budget&){withhold("budget","budget");}
 catch(const pilot::Invalid&){withhold("unavailable","invalid");}
 // Authority is checked again outside the unavailable-data handler: revocation never becomes publishable data.
 authority();const auto end=io.now();need(end>=begin);
 if(end-begin>budget_ns&&result["outcome"]!="skipped_age")withhold("budget","budget");
 result["timing"]["end_ns"]=std::to_string(end);result["timing"]["end_at"]=io.utc();
 validate(result,expected,mode);authority();return result;
}
}
