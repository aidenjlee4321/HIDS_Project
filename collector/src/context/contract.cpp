#include "hids/context/contract.hpp"
#include <charconv>
#include <ctime>
#include <limits>
namespace hids::context {
namespace {
void require(bool v){if(!v)throw pilot::Invalid();}
bool identifier(const Json& value,bool version4=true){
 if(!value.is_string())return false;
 const auto& text=value.get_ref<const std::string&>();if(text.size()!=36)return false;
 for(std::size_t i=0;i<text.size();++i){
  if(i==8||i==13||i==18||i==23){if(text[i]!='-')return false;}
  else if(!((text[i]>='0'&&text[i]<='9')||(text[i]>='a'&&text[i]<='f')))return false;
 }
 return !version4||(text[14]=='4'&&(text[19]=='8'||text[19]=='9'||text[19]=='a'||text[19]=='b'));
}
void keys(const Json& v,std::initializer_list<const char*> names){
 require(v.is_object()&&v.size()==names.size());for(auto n:names)require(v.contains(n));
}
void integer(const Json& v,std::uint64_t lo,std::uint64_t hi){
 require(v.is_number_integer()&&(v.is_number_unsigned()||v.get<std::int64_t>()>=0));
 const auto n=v.get<std::uint64_t>();require(lo<=n&&n<=hi);
}
bool one(const Json& v,std::initializer_list<const char*> values){
 if(!v.is_string())return false;
 for(auto s:values)if(v==s)return true;
 return false;
}
std::string encode(std::string_view bytes){
 static constexpr char alphabet[]="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 std::string out;out.reserve(((bytes.size()+2)/3)*4);
 for(std::size_t i=0;i<bytes.size();i+=3){
  const auto a=static_cast<unsigned char>(bytes[i]);
  const auto b=i+1<bytes.size()?static_cast<unsigned char>(bytes[i+1]):0U;
  const auto c=i+2<bytes.size()?static_cast<unsigned char>(bytes[i+2]):0U;
  out+=alphabet[a>>2U];out+=alphabet[((a&3U)<<4U)|(b>>4U)];
  out+=i+1<bytes.size()?alphabet[((b&15U)<<2U)|(c>>6U)]:'=';
  out+=i+2<bytes.size()?alphabet[c&63U]:'=';
 }
 return out;
}
void cause(const Json& v){
 keys(v,{"event_id","pid","tid","action"});require(identifier(v["event_id"])&&one(v["action"],{"fork","exec"}));
 integer(v["pid"],1,2147483647);integer(v["tid"],1,2147483647);
}
void envelope(const Json& v,const Json& expected,std::string_view kind,std::string_view mode){
 integer(v["protocol_version"],1,1);require(v["contract_version"]==version&&v["message_type"]==kind);
 scope(expected,mode);scope(v["source"],mode);require(v["source"]==expected&&identifier(v["sample_id"]));cause(v["cause"]);
}
void field(const Json& v,bool executable){
 keys(v,{"state","value"});require(one(v["state"],{"observed","denied","exited","changed","invalid","budget","skipped_age","unavailable_identity","not_observed"}));
 if(v["state"]!="observed")require(v["value"].is_null());
 else if(executable)(void)executable_bytes(v["value"]);
 else integer(v["value"],0,4294967295ULL);
}
}
std::uint64_t decimal(const Json& v){
 require(v.is_string());const auto& text=v.get_ref<const std::string&>();
 require(!text.empty()&&text.size()<=20&&(text.size()==1||text[0]!='0'));
 for(char c:text)require(c>='0'&&c<='9');
 std::uint64_t result=0;const auto parsed=std::from_chars(text.data(),text.data()+text.size(),result);
 require(parsed.ec==std::errc{}&&parsed.ptr==text.data()+text.size());return result;
}
void scope(const Json& v,std::string_view mode){
 keys(v,{"adapter","profile","mode","source_id","activation_id","lifecycle_activation_id","boot_id","generation"});
 require((mode=="live"||mode=="synthetic")&&v["mode"]==mode&&v["adapter"]=="linux.procfs"&&v["profile"]==profile);
 for(auto key:{"source_id","activation_id","lifecycle_activation_id","generation"})require(identifier(v[key]));
 require(identifier(v["boot_id"],false));
}
void request(const Json& v,const Json& expected,std::string_view mode){
 keys(v,{"protocol_version","contract_version","message_type","sample_id","source","cause","queued_ns","clock"});
 envelope(v,expected,"request",mode);require(v["clock"]=="CLOCK_MONOTONIC");(void)decimal(v["queued_ns"]);
 // Closed field validation above already restricts depth and every string to
 // bounded ASCII. Incoming wire bytes still use the duplicate-aware parser.
 require(v.dump().size()<=request_limit);
}
Json executable_value(std::string_view bytes){
 require(!bytes.empty()&&bytes.size()<4096&&bytes.find('\0')==bytes.npos);
 const auto encoded=encode(bytes);auto chunks=Json::array();
 for(std::size_t i=0;i<encoded.size();i+=256)chunks.push_back(encoded.substr(i,256));
 return chunks;
}
std::string executable_bytes(const Json& v){
 require(v.is_array()&&!v.empty()&&v.size()<=22);std::string text;
 for(std::size_t i=0;i<v.size();++i){
  require(v[i].is_string());const auto& chunk=v[i].get_ref<const std::string&>();
  require(!chunk.empty()&&chunk.size()<=256&&(i+1==v.size()||chunk.size()==256));text+=chunk;
 }
 require(text.size()<=5460&&text.size()%4==0);
 static const std::string alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 std::string raw;
 for(std::size_t i=0;i<text.size();i+=4){
  std::uint32_t bits=0;unsigned padding=0;
  for(unsigned j=0;j<4;++j){
   const char ch=text[i+j];
   if(ch=='='){require(i+4==text.size()&&j>=2);++padding;bits<<=6U;}
   else {require(padding==0);const auto n=alphabet.find(ch);require(n!=alphabet.npos);bits=(bits<<6U)|static_cast<std::uint32_t>(n);}
  }
  raw+=static_cast<char>((bits>>16U)&255U);if(padding<2)raw+=static_cast<char>((bits>>8U)&255U);if(padding<1)raw+=static_cast<char>(bits&255U);
 }
 require(!raw.empty()&&raw.size()<4096&&raw.find('\0')==raw.npos&&encode(raw)==text);return raw;
}
void validate(const Json& v,const Json& expected,std::string_view mode){
 keys(v,{"protocol_version","contract_version","message_type","sample_id","source","cause","timing","witness","fields","outcome","historical_event_association"});
 envelope(v,expected,"sample",mode);require(v["historical_event_association"]=="unverified");
 const auto& t=v["timing"];keys(t,{"queued_ns","begin_ns","end_ns","clock","begin_at","end_at"});require(t["clock"]=="CLOCK_MONOTONIC");
 const auto queued=decimal(t["queued_ns"]),begin=decimal(t["begin_ns"]),end=decimal(t["end_ns"]);require(queued<=begin&&begin<=end);
 pilot::timestamp_valid(t["begin_at"]);pilot::timestamp_valid(t["end_at"]);
 const auto& w=v["witness"];keys(w,{"before_ticks","after_ticks","ticks_per_second","consistency"});require(one(w["consistency"],{"consistent","changed","unknown"}));
 for(auto key:{"before_ticks","after_ticks"})if(!w[key].is_null())(void)decimal(w[key]);
 if(!w["ticks_per_second"].is_null())integer(w["ticks_per_second"],1,1000000);
 if(!w["before_ticks"].is_null()||!w["after_ticks"].is_null())require(!w["ticks_per_second"].is_null());
 const auto& f=v["fields"];keys(f,{"executable","real_uid","effective_uid"});
 for(auto it=f.begin();it!=f.end();++it)field(it.value(),it.key()=="executable");
 const auto& out=v["outcome"];require(one(out,{"sampled","unavailable","changed","budget","skipped_age"}));
 if(out!="skipped_age")require(begin-queued<=age_ns);
 if(out!="budget"&&out!="skipped_age")require(end-begin<=budget_ns);
 if(out=="unavailable")for(const auto& value:f)require(!one(value["state"],{"changed","budget","skipped_age"}));
 if(out=="sampled"){
  require(begin-queued<=age_ns&&end-begin<=budget_ns&&w["consistency"]=="consistent"&&!w["before_ticks"].is_null()&&w["before_ticks"]==w["after_ticks"]&&!w["ticks_per_second"].is_null());
  for(const auto& value:f)require(!one(value["state"],{"changed","budget","skipped_age","unavailable_identity"}));
 }else{
  for(const auto& value:f)require(value["value"].is_null()&&value["state"]!="observed");
  if(out=="changed"){require(w["consistency"]=="changed");for(const auto& value:f)require(value["state"]=="changed");}
  else require(w["consistency"]=="unknown");
  if(out=="skipped_age"){require(begin-queued>age_ns);for(const auto& value:f)require(value["state"]=="skipped_age");}
  if(out=="budget")for(const auto& value:f)require(value["state"]=="budget");
 }
 // The closed shapes, enums, decimal/UUID/timestamp grammars and canonical
 // base64 chunks already enforce the parser's depth/ASCII/string constraints.
 require(v.dump().size()<=result_limit);
}
std::uint64_t monotonic_ns(){
 timespec value{};require(clock_gettime(CLOCK_MONOTONIC,&value)==0&&value.tv_sec>=0&&value.tv_nsec>=0&&value.tv_nsec<1000000000);
 const auto seconds=static_cast<std::uint64_t>(value.tv_sec),ns=static_cast<std::uint64_t>(value.tv_nsec);
 require(seconds<=(std::numeric_limits<std::uint64_t>::max()-ns)/1000000000ULL);return seconds*1000000000ULL+ns;
}
}
