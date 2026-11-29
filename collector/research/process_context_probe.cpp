// Controlled Linux lab only. No cn_proc subscription, process scan or HIDS store.
// Reads only self and its direct child, or a root-controller-created fixture PID.
#include <algorithm>
#include <array>
#include <cerrno>
#include <charconv>
#include <chrono>
#include <csignal>
#include <cstdint>
#include <fcntl.h>
#include <fstream>
#include <iostream>
#include <poll.h>
#include <sstream>
#include <stdexcept>
#include <string>
#include <sys/prctl.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <sys/wait.h>
#include <unistd.h>

static void need(bool v) { if (!v) throw std::runtime_error("probe refused"); }
static std::string read_file(const std::string& p, size_t cap) {
 int fd=open(p.c_str(),O_RDONLY|O_CLOEXEC|O_NOFOLLOW);need(fd>=0);
 std::string out;std::array<char,1024> b{};
 try { for (;;) {auto n=read(fd,b.data(),std::min(b.size(),cap+1-out.size()));if(n<0&&errno==EINTR)continue;need(n>=0);if(!n)break;out.append(b.data(),static_cast<size_t>(n));need(out.size()<=cap);} }
 catch(...) {close(fd);throw;} close(fd);return out;
}
static uint64_t number(const std::string& s) {uint64_t n=0;auto r=std::from_chars(s.data(),s.data()+s.size(),n);need(r.ec==std::errc{}&&r.ptr==s.data()+s.size());return n;}
static std::string base(pid_t pid) {need(pid>0);return "/proc/"+std::to_string(pid);}
static uint64_t start(pid_t pid) {
 auto text=read_file(base(pid)+"/stat",4096);auto end=text.rfind(')');need(end!=std::string::npos);
 std::istringstream fields(text.substr(end+1));std::string field;
 for(int n=3;n<=22;++n){need(static_cast<bool>(fields>>field));}
 return number(field);
}
static std::array<uint64_t,4> uids(pid_t pid) {
 auto text=read_file(base(pid)+"/status",8192);std::istringstream lines(text);std::string line;
 while(std::getline(lines,line)) {
  if(!line.starts_with("Uid:"))continue;
  std::istringstream row(line.substr(4));std::array<uint64_t,4> out{};std::string n;
  for(auto& value:out){need(static_cast<bool>(row>>n));value=number(n);need(value<=UINT32_MAX);}
  need(!(row>>n));return out;
 }
 throw std::runtime_error("UID unavailable");
}
static bool isolated() {
 if(getuid()==0||getuid()!=geteuid()||getgid()!=getegid())return false;
 auto text=read_file("/proc/self/status",8192);std::istringstream lines(text);std::string line;int count=0;
 while(std::getline(lines,line)){
  for(auto k:{"CapEff:","CapPrm:","CapBnd:","CapInh:","CapAmb:"})if(line.starts_with(k)){auto n=line.substr(line.find(':')+1);need(n.find_first_not_of(" \t0")==std::string::npos);++count;}
 }
 int n=getgroups(0,nullptr);if(n<0||n>16)return false;std::array<gid_t,16> groups{};if(getgroups(n,groups.data())!=n)return false;for(int i=0;i<n;++i)if(groups[static_cast<size_t>(i)]!=getgid())return false;
 return count==5&&prctl(PR_GET_NO_NEW_PRIVS,0,0,0,0)==1;
}
struct Link {std::string value;int error;};
static Link executable(pid_t pid) {
 std::array<char,4096> b{};auto n=readlink((base(pid)+"/exe").c_str(),b.data(),b.size());
 if(n<0){return {{},errno};}
 if(static_cast<size_t>(n)==b.size()){return {{},EOVERFLOW};}
 return {std::string(b.data(),static_cast<size_t>(n)),0};
}
static bool dead(int fd) {pollfd p{fd,POLLIN,0};need(poll(&p,1,0)>=0);return (p.revents&(POLLIN|POLLHUP))!=0;}
struct Child {pid_t pid=-1;int pin=-1;~Child(){if(pid>0){kill(pid,SIGTERM);while(waitpid(pid,nullptr,0)<0&&errno==EINTR){}}if(pin>=0)close(pin);}};
static void ready(int fd) {pollfd p{fd,POLLIN,0};need(poll(&p,1,3000)>0);char c=0;need(read(fd,&c,1)==1&&c=='R');}
int main(int argc,char** argv) {
 try {
  signal(SIGCHLD,SIG_DFL);need(isolated());
  if(argc==4&&std::string(argv[1])=="--fixture-pid") {
   auto n=number(argv[2]),uid=number(argv[3]);need(n>0&&n<=INT32_MAX&&uid<=UINT32_MAX&&uid!=getuid());pid_t pid=static_cast<pid_t>(n);
   struct stat info{};need(stat(base(pid).c_str(),&info)==0&&info.st_uid==uid);
   int pin=static_cast<int>(syscall(SYS_pidfd_open,pid,0));need(pin>=0);auto link=executable(pid);bool stat_ok=false,uid_ok=false;
   try {stat_ok=start(pid)>0;}catch(...){}try{uid_ok=uids(pid)[0]==uid;}catch(...){}
   bool alive=!dead(pin);close(pin);
   std::cout<<"{\"format\":\"hids.context-lab/1\",\"mode\":\"other_uid_fixture\",\"isolated\":true,\"target_alive\":"<<(alive?"true":"false")<<",\"exe_readable\":"<<(!link.error?"true":"false")<<",\"exe_denied\":"<<((link.error==EACCES||link.error==EPERM)?"true":"false")<<",\"uid_readable\":"<<(uid_ok?"true":"false")<<",\"start_ticks_readable\":"<<(stat_ok?"true":"false")<<"}\n";return alive?0:1;
  }
  need(argc==1);int command[2],ack[2];need(pipe2(command,O_CLOEXEC)==0&&pipe2(ack,O_CLOEXEC)==0);Child child;child.pid=fork();need(child.pid>=0);
  if(child.pid==0){close(command[1]);close(ack[0]);if(prctl(PR_SET_NAME,"hids ) trial",0,0,0)!=0)_exit(5);char r='R';if(write(ack[1],&r,1)!=1)_exit(2);char c=0;if(read(command[0],&c,1)!=1||c!='E')_exit(3);execl("/usr/bin/sleep","sleep","10",nullptr);_exit(4);}
  close(command[0]);close(ack[1]);ready(ack[0]);close(ack[0]);child.pin=static_cast<int>(syscall(SYS_pidfd_open,child.pid,0));need(child.pin>=0&&!dead(child.pin));
  auto before=executable(child.pid);auto ticks=start(child.pid);auto identity=uids(child.pid);need(!before.error&&ticks>0&&identity[0]==getuid());
  char e='E';need(write(command[1],&e,1)==1);close(command[1]);bool changed=false,same=false;
  for(int n=0;n<100;++n){auto after=executable(child.pid);need(!dead(child.pin));if(!after.error&&after.value!=before.value){changed=true;same=start(child.pid)==ticks;break;}usleep(10000);}
  need(changed&&same);need(kill(child.pid,SIGTERM)==0);need(waitpid(child.pid,nullptr,0)==child.pid);child.pid=-1;bool signalled=dead(child.pin);need(signalled);
  std::cout<<"{\"format\":\"hids.context-lab/1\",\"mode\":\"owned_exec_fixture\",\"isolated\":true,\"owned_exe_readable\":true,\"owned_uid_readable\":true,\"stat_parser_handles_parentheses\":true,\"same_start_ticks_different_executable\":true,\"pidfd_reports_exit\":true,\"clock_ticks_per_second\":"<<sysconf(_SC_CLK_TCK)<<"}\n";return 0;
 }catch(...){std::cerr<<"Controlled context probe refused or failed\n";return 1;}
}
