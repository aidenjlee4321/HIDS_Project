#include "hids/context/authority.hpp"
#include "hids/context/client.hpp"
#include "hids/context/sampler.hpp"
#include "hids/process/runtime.hpp"
#include <csignal>
#include <poll.h>
#include <fcntl.h>
#include <sys/file.h>
#include <sys/stat.h>
#include <sys/socket.h>
#include <unistd.h>
namespace {volatile std::sig_atomic_t stopped=0;void stop(int){stopped=1;}}
int main(int argc,char**){
 int fd=-1;
 try{
  using namespace hids;using namespace hids::context;
  if(argc!=1||!processlive::role_credentials())return 2;
  const auto cfg=trusted("/run/hids/context/reader.json");
  if(!cfg.is_object()||cfg.size()!=3||!cfg.at("reader_uid").is_number_unsigned()||!cfg.at("backend_uid").is_number_unsigned())return 2;
  const auto source=cfg.at("source");const auto reader=cfg.at("reader_uid").get<unsigned>(),backend=cfg.at("backend_uid").get<unsigned>();
  if(reader!=::geteuid())return 2;
  auto grant=[&]{if(stopped)throw pilot::Invalid();authority(source,reader,backend);};grant();
  const int claim=::open("/run/hids/context-reader/started.json",O_RDWR|O_NOFOLLOW|O_CLOEXEC|O_NONBLOCK);
  if(claim<0)return 2;
  struct stat info{};
  const bool unused=::flock(claim,LOCK_EX|LOCK_NB)==0&&::fstat(claim,&info)==0&&S_ISREG(info.st_mode)&&info.st_uid==0&&info.st_gid==::getgid()&&(info.st_mode&0777)==0660&&info.st_nlink==1&&info.st_size==0;
  if(!unused){::close(claim);return 2;}
  try{grant();}catch(...){::close(claim);throw;}
  const auto marker=Json({{"version",1},{"source",source}}).dump();
  const bool claimed=::write(claim,marker.data(),marker.size())==static_cast<ssize_t>(marker.size())&&::fsync(claim)==0;
  ::close(claim);if(!claimed)return 2;
  for(const int sig:{SIGTERM,SIGINT,SIGHUP})if(std::signal(sig,stop)==SIG_ERR)return 2;
  // Compile the shared timestamp validator before declaring this peer ready
  // for timed work. This validates a constant, never a fabricated observation.
  pilot::timestamp_valid("2000-01-01T00:00:00.000000Z");
  fd=connect_once("/run/hids/context/reader.sock",0);ProcIo io;std::string input;bool awaiting_ack=false;Json frozen;
  std::string outgoing;
  while(!stopped){
   grant();pollfd wait{fd,static_cast<short>(POLLIN|(outgoing.empty()?0:POLLOUT)),0};
   if(::poll(&wait,1,50)<0){if(errno==EINTR)continue;throw pilot::Invalid();}
   if(wait.revents&(POLLERR|POLLHUP|POLLNVAL))throw pilot::Invalid();
   if((wait.revents&POLLOUT)&&!outgoing.empty()){
    grant();const auto n=::send(fd,outgoing.data(),outgoing.size(),MSG_DONTWAIT|MSG_NOSIGNAL);
    if(n>0)outgoing.erase(0,static_cast<std::size_t>(n));
    else if(n==0||(errno!=EAGAIN&&errno!=EWOULDBLOCK&&errno!=EINTR))throw pilot::Invalid();
   }
   if(!(wait.revents&POLLIN))continue;
   char buffer[1024];const auto n=::recv(fd,buffer,sizeof(buffer),MSG_DONTWAIT);
   if(n<0&&(errno==EAGAIN||errno==EWOULDBLOCK||errno==EINTR))continue;
   if(n<=0)throw pilot::Invalid();
   for(ssize_t i=0;i<n;++i){
    if(buffer[i]!='\n'){if(input.size()>=request_limit||buffer[i]=='\r')throw pilot::Invalid();input+=buffer[i];continue;}
    const auto value=pilot::parse(input,request_limit);input.clear();grant();
    if(awaiting_ack){
     Json expected={{"protocol_version",1},{"message_type","context_ack"},{"sample_id",frozen.at("sample_id")},{"result","stored"}};
     auto duplicate=expected;duplicate["result"]="duplicate";
     if(!outgoing.empty()||(value!=expected&&value!=duplicate))throw pilot::Invalid();
     awaiting_ack=false;frozen=nullptr;
    }else{
     if(!outgoing.empty())throw pilot::Invalid();
     frozen=hids::context::sample(value,source,"live",io,grant);grant();outgoing=frozen.dump()+"\n";awaiting_ack=true;
    }
   }
  }
  if(fd>=0)::close(fd);
  return 0;
 }catch(...){if(fd>=0)::close(fd);return stopped?0:1;}
}
