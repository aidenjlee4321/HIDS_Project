#include "hids/context/client.hpp"
#include "hids/context/authority.hpp"
#include <cerrno>
#include <cstring>
#include <sys/random.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>
namespace hids::context {
int connect_once(const std::string& path,unsigned uid){
 if(path.empty()||path.size()>=sizeof(sockaddr_un{}.sun_path))throw pilot::Invalid();
 const int fd=::socket(AF_UNIX,SOCK_STREAM|SOCK_CLOEXEC|SOCK_NONBLOCK,0);if(fd<0)throw pilot::Invalid();
 try{
  sockaddr_un address{};address.sun_family=AF_UNIX;std::memcpy(address.sun_path,path.c_str(),path.size()+1);
  // Local Unix connect either succeeds now or this optional component refuses;
  // there is no reconnect loop or wait in the lifecycle path.
  if(::connect(fd,reinterpret_cast<sockaddr*>(&address),sizeof(address))!=0)throw pilot::Invalid();
  ucred peer{};socklen_t size=sizeof(peer);
  if(::getsockopt(fd,SOL_SOCKET,SO_PEERCRED,&peer,&size)!=0||peer.uid!=uid)throw pilot::Invalid();
  const int buffer=4096;if(::setsockopt(fd,SOL_SOCKET,SO_SNDBUF,&buffer,sizeof(buffer))!=0)throw pilot::Invalid();
  return fd;
 }catch(...){::close(fd);throw;}
}
Emitter::~Emitter(){disable();}
void Emitter::disable() noexcept {if(fd_>=0)::close(fd_);fd_=-1;pending_.clear();}
void Emitter::initialize(const Json& lifecycle) noexcept {
 disable();try{
  const auto cfg=trusted("/run/hids/context/producer.json");
  if(!cfg.is_object()||cfg.size()!=3)throw pilot::Invalid();
  source_=cfg.at("source");scope(source_,"live");
  if(source_["source_id"]!=lifecycle.at("source_id")||source_["lifecycle_activation_id"]!=lifecycle.at("activation_id")||source_["boot_id"]!=lifecycle.at("boot_id"))throw pilot::Invalid();
  if(!cfg.at("reader_uid").is_number_unsigned()||!cfg.at("backend_uid").is_number_unsigned())throw pilot::Invalid();
  reader_=cfg.at("reader_uid").get<unsigned>();backend_=cfg.at("backend_uid").get<unsigned>();
  authority(source_,reader_,backend_);fd_=connect_once("/run/hids/context/requests.sock",0);updated_=monotonic_ns();
 }catch(...){disable();}
}
void Emitter::flush(){
 if(pending_.empty())return;
 const auto n=::send(fd_,pending_.data(),pending_.size(),MSG_DONTWAIT|MSG_NOSIGNAL);
 if(n<0&&(errno==EAGAIN||errno==EWOULDBLOCK||errno==EINTR))return;
 if(n<=0)throw pilot::Invalid();
 pending_.erase(0,static_cast<std::size_t>(n));
}
void Emitter::tick() noexcept {
 if(fd_<0)return;
 try{
  authority(source_,reader_,backend_);flush();const auto now=monotonic_ns();
  if(pending_.empty()&&now-reported_>=1000000000ULL){
   const Json status={{"protocol_version",1},{"message_type","producer_status"},{"source",source_},
    {"rate_rejected",rate_rejected_},{"queue_rejected",queue_rejected_}};
   pending_=status.dump()+"\n";reported_=now;flush();
  }
 }catch(...){disable();}
}
void Emitter::observe(const Json& event) noexcept {
 if(fd_<0)return;
 try{
  authority(source_,reader_,backend_);flush();
  const auto& native=event.at("native");const auto& action=event.at("normalized").at("event").at("action");
  if(action!="fork"&&action!="exec")return;
  const auto now=monotonic_ns();if(now<updated_)throw pilot::Invalid();
  const auto delta=std::min<std::uint64_t>(now-updated_,1000000000ULL);tokens_=std::min<std::uint64_t>(32000000000ULL,tokens_+delta*32);updated_=now;
  if(!pending_.empty()){if(queue_rejected_<UINT32_MAX)++queue_rejected_;return;}
  if(tokens_<1000000000ULL){if(rate_rejected_<UINT32_MAX)++rate_rejected_;return;}
  tokens_-=1000000000ULL;
  const auto id=pilot::uuid_v4([](void* p,std::size_t n)->ssize_t{return ::getrandom(p,n,0);});
  const Json value={{"protocol_version",1},{"contract_version",version},{"message_type","request"},{"sample_id",id},{"source",source_},
   {"cause",{{"event_id",event.at("event_id")},{"pid",native.at("tgid")},{"tid",native.at("tid")},{"action",action}}},
   {"queued_ns",std::to_string(now)},{"clock","CLOCK_MONOTONIC"}};
  request(value,source_,"live");pending_=value.dump()+"\n";flush();
 }catch(...){disable();}
}
}
