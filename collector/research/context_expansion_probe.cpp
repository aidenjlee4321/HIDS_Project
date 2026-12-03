// Controlled CE-1 research only. No subscription, scan, product store or rules.
// Native reads are confined to self and explicitly created descendant fixtures.
#include <atomic>
#include <algorithm>
#include <array>
#include <cerrno>
#include <charconv>
#include <chrono>
#include <csignal>
#include <cstdint>
#include <fcntl.h>
#include <iostream>
#include <new>
#include <poll.h>
#include <pthread.h>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <sys/prctl.h>
#include <sys/resource.h>
#include <sys/syscall.h>
#include <sys/wait.h>
#include <unistd.h>
#include "context_binding_model.hpp"

namespace {
void need(bool ok) { if (!ok) throw std::runtime_error("controlled probe refused"); }
uint64_t number(const std::string& s) {
 uint64_t n=0; const auto r=std::from_chars(s.data(),s.data()+s.size(),n);
 need(!s.empty() && r.ec==std::errc{} && r.ptr==s.data()+s.size()); return n;
}
void bounded(const std::string& s,size_t cap) { need(s.size()<=cap && s.find('\0')==std::string::npos); }
uint64_t start_ticks(const std::string& s) {
 bounded(s,4096); const auto left=s.find('('),right=s.rfind(')');
 need(left!=std::string::npos && right!=std::string::npos && left<right);
 auto pid=s.substr(0,left); while(!pid.empty() && pid.back()==' ') pid.pop_back();
 need(number(pid)>0 && right+1<s.size() && s[right+1]==' ');
 std::istringstream rest(s.substr(right+1)); std::string field;
 for(int i=3;i<=22;++i) need(static_cast<bool>(rest>>field));
 return number(field);
}
std::array<uint64_t,4> uid_values(const std::string& s) {
 bounded(s,8192); std::istringstream lines(s); std::string line; bool found=false;
 std::array<uint64_t,4> out{};
 while(std::getline(lines,line)) if(line.starts_with("Uid:")) {
  need(!found); found=true; std::istringstream row(line.substr(4)); std::string n;
  for(auto& v:out) { need(static_cast<bool>(row>>n)); v=number(n); need(v<=UINT32_MAX); }
  need(!(row>>n));
 }
 need(found); return out;
}
std::string stat_fixture(const std::string& name,const std::string& ticks) {
 std::string s="17 ("+name+") S";
 for(int i=4;i<22;++i) s+=" 0";
 return s+" "+ticks+" 0 0\n";
}
template<class F> void rejects(F f) { bool rejected=false; try { f(); } catch(const std::runtime_error&) { rejected=true; } need(rejected); }
void offline() {
 unsigned checks=0;
 for(const auto& name:{"ordinary","spaces and ) parentheses (","line\nbreak"}) {
  need(start_ticks(stat_fixture(name,"18446744073709551615"))==UINT64_MAX); ++checks;
 }
 for(const auto& ticks:{"-1","+1","1x","18446744073709551616"}) {
  rejects([&]{start_ticks(stat_fixture("name",ticks));}); ++checks;
 }
 for(const auto& bad:{std::string("17 no comm"),std::string("17 (name) S 0"),std::string(4097,'x'),std::string("17 (name) S\0",12)}) {
  rejects([&]{start_ticks(bad);}); ++checks;
 }
 need(uid_values("Name:\tfixture\nUid:\t0 1 2 4294967295\n")==std::array<uint64_t,4>{0,1,2,UINT32_MAX}); ++checks;
 for(const auto& bad:{"Uid: 1 2 3\n","Uid: 1 2 3 4 5\n","Uid: 1 -2 3 4\n","Uid: 1 2 3 4294967296\n","Uid: 1 2 3 4\nUid: 1 2 3 4\n","NoUid: 1 2 3 4\n"}) {
  rejects([&]{uid_values(bad);}); ++checks;
 }
 rejects([]{uid_values(std::string(8193,'x'));}); ++checks;
 // Deterministic counterexamples: equality is a sample witness, not event binding.
 const auto same=start_ticks(stat_fixture("one","10"));
 need(same!=start_ticks(stat_fixture("one","11"))); ++checks;
 need(same==start_ticks(stat_fixture("different executable name","10"))); ++checks;
 std::cout<<"{\"format\":\"hids.context-expansion-lab/1\",\"mode\":\"offline\",\"checks\":"<<checks<<",\"event_binding_claimed\":false}\n";
}
void binding_model() {
 using namespace hids_context_lab;
 const Witness original{1,2,17,100,200,300,true}; unsigned checks=0;
 auto expect=[&](Witness before,Witness after,State state) {
  const auto result=assess(before,after); need(result.sample_state==state && !result.historical_event_association); ++checks;
 };
 expect(original,original,State::stable_sample);
 for(int field=0;field<4;++field) {
  auto changed=original;
  if(field==0) ++changed.boot;
  if(field==1) ++changed.namespace_id;
  if(field==2) ++changed.pid;
  if(field==3) ++changed.start_ticks;
  expect(original,changed,State::identity_changed);
 }
 auto changed=original; ++changed.executable_token; expect(original,changed,State::attributes_changed);
 changed=original; ++changed.uid; expect(original,changed,State::attributes_changed);
 changed=original; changed.alive=false; expect(original,changed,State::exited); expect(changed,original,State::exited);
 // Reuse before lookup: two consistent samples of the replacement cannot bind
 // to the earlier event. Equal sampled PIDs are insufficient evidence.
 changed=original; ++changed.start_ticks; expect(changed,changed,State::stable_sample);
 // An exec/credential ABA between endpoints is invisible to this model.
 expect(original,original,State::stable_sample);
 // Start ticks have finite precision; equal ticks are not a uniqueness proof.
 expect(original,original,State::stable_sample);
 std::cout<<"{\"format\":\"hids.context-expansion-lab/1\",\"mode\":\"binding_model\",\"checks\":"<<checks<<",\"synthetic_only\":true,\"event_binding_claimed\":false}\n";
}
std::string read_bounded_fd(int fd,size_t cap,bool allocation_fault=false) {
 std::string out; std::array<char,1024> b{};
 for(;;) {
   const auto n=read(fd,b.data(),std::min(b.size(),cap+1-out.size()));
   if(n<0 && errno==EINTR) continue;
   need(n>=0); if(!n) break;
   if(allocation_fault) throw std::bad_alloc{};
   out.append(b.data(),static_cast<size_t>(n)); need(out.size()<=cap);
 }
 return out;
}
std::string read_bounded(const std::string& path,size_t cap,bool allocation_fault=false) {
 const int fd=open(path.c_str(),O_RDONLY|O_CLOEXEC|O_NOFOLLOW); need(fd>=0);
 std::string out;
 try { out=read_bounded_fd(fd,cap,allocation_fault); }
 catch(...) { close(fd); throw; }
 close(fd); return out;
}
std::string read_at(int directory,const char* name,size_t cap) {
 const int fd=openat(directory,name,O_RDONLY|O_CLOEXEC|O_NOFOLLOW); need(fd>=0);
 std::string out; try { out=read_bounded_fd(fd,cap); } catch(...) { close(fd); throw; }
 close(fd); return out;
}
bool isolated() {
 if(getuid()==0 || getuid()!=geteuid() || getgid()!=getegid() || prctl(PR_GET_NO_NEW_PRIVS,0,0,0,0)!=1) return false;
 const auto s=read_bounded("/proc/self/status",8192); unsigned seen=0;
 std::istringstream lines(s); std::string line;
 while(std::getline(lines,line)) for(const auto* key:{"CapEff:","CapPrm:","CapBnd:","CapInh:","CapAmb:"}) if(line.starts_with(key)) {
  need(line.substr(line.find(':')+1).find_first_not_of(" \t0")==std::string::npos); ++seen;
 }
 const int n=getgroups(0,nullptr); need(n>=0 && n<=16); std::array<gid_t,16> groups{};
 need(getgroups(n,groups.data())==n); for(int i=0;i<n;++i) need(groups[static_cast<size_t>(i)]==getgid());
 return seen==5;
}
std::string base(pid_t pid) { need(pid>0); return "/proc/"+std::to_string(pid); }
struct Link { std::string text; int error; };
Link executable_at(int proc) {
 std::array<char,4096> b{}; const auto n=readlinkat(proc,"exe",b.data(),b.size());
 if(n<0) return {{},errno};
 if(static_cast<size_t>(n)==b.size()) return {{},EOVERFLOW};
 return {std::string(b.data(),static_cast<size_t>(n)),0};
}
bool dead(int fd) { pollfd p{fd,POLLIN,0}; need(poll(&p,1,0)>=0); need(!(p.revents&(POLLERR|POLLNVAL))); return (p.revents&(POLLIN|POLLHUP))!=0; }
void byte(int fd,char c) { need(write(fd,&c,1)==1); }
char receive(int fd) { pollfd p{fd,POLLIN,0}; need(poll(&p,1,3000)>0); char c=0; need(read(fd,&c,1)==1); return c; }
struct Fd { int value=-1; ~Fd(){ if(value>=0) close(value); } };
struct Child {
 pid_t pid=-1;
 ~Child(){ if(pid>0) { kill(pid,SIGKILL); while(waitpid(pid,nullptr,0)<0 && errno==EINTR) {} } }
 void reap(){ pid_t result; do { result=waitpid(pid,nullptr,0); } while(result<0 && errno==EINTR); need(result==pid); pid=-1; }
};
void send_id(int fd,pid_t id) { need(id>0); const uint32_t v=static_cast<uint32_t>(id); need(write(fd,&v,sizeof(v))==sizeof(v)); }
pid_t receive_id(int fd) {
 pollfd p{fd,POLLIN,0}; need(poll(&p,1,3000)>0); uint32_t v=0;
 need(read(fd,&v,sizeof(v))==sizeof(v) && v>0 && v<=INT32_MAX); return static_cast<pid_t>(v);
}
struct Worker { int in; int out; };
void* worker(void* raw) {
 const auto args=*static_cast<Worker*>(raw);
 byte(args.out,'L');
 if(receive(args.in)=='X') _exit(0);
 _exit(7);
}
struct ExecWorker { int in; int out; const char* self; };
void* exec_worker(void* raw) {
 const auto args=*static_cast<ExecWorker*>(raw);
 send_id(args.out,static_cast<pid_t>(syscall(SYS_gettid)));
 const auto in=std::to_string(args.in),out=std::to_string(args.out);
 execl(args.self,args.self,"--fixture",in.c_str(),out.c_str(),"2",nullptr); _exit(9);
}
void fixture(int in,int out,const char* self,int stage) {
 need(prctl(PR_SET_NAME,"hids ) ce1",0,0,0)==0); byte(out,'R');
 for(;;) {
  const char c=receive(in);
  if(c=='D') { need(prctl(PR_SET_DUMPABLE,0,0,0,0)==0); byte(out,'D'); }
  else if(c=='U') { need(prctl(PR_SET_DUMPABLE,1,0,0,0)==0); byte(out,'U'); }
  else if(c=='E') {
   need(stage==1); const auto a=std::to_string(in),b=std::to_string(out);
   execl(self,self,"--fixture",a.c_str(),b.c_str(),"2",nullptr); _exit(3);
  } else if(c=='S') { need(stage==2); execl("/usr/bin/sleep","sleep","10",nullptr); _exit(4); }
  else if(c=='L') {
   static Worker args{}; args={in,out}; pthread_t thread{}; need(pthread_create(&thread,nullptr,worker,&args)==0);
   // Exit only this thread; the controlled worker keeps the process alive.
   syscall(SYS_exit,0); __builtin_unreachable();
  }
  else if(c=='N') {
   static ExecWorker args{}; args={in,out,self}; pthread_t thread{};
   need(pthread_create(&thread,nullptr,exec_worker,&args)==0);
   for(;;) pause(); // Successful worker exec replaces this leader as well.
  }
  else if(c=='X') _exit(0);
  else throw std::runtime_error("fixture protocol");
 }
}
void live(const char* self) {
 need(isolated()); signal(SIGCHLD,SIG_DFL);
 int command[2],ack[2]; need(pipe2(command,O_CLOEXEC)==0); need(pipe2(ack,O_CLOEXEC)==0);
 Child child; child.pid=fork(); need(child.pid>=0);
 if(child.pid==0) {
  close(command[1]); close(ack[0]);
  need(fcntl(command[0],F_SETFD,0)==0 && fcntl(ack[1],F_SETFD,0)==0);
  fixture(command[0],ack[1],self,1); _exit(5);
 }
 close(command[0]); close(ack[1]); Fd in{ack[0]},out{command[1]};
 need(receive(in.value)=='R'); Fd pin{static_cast<int>(syscall(SYS_pidfd_open,child.pid,0))}; need(pin.value>=0);
 const auto path=base(child.pid); Fd proc{open(path.c_str(),O_PATH|O_DIRECTORY|O_CLOEXEC)}; need(proc.value>=0);
 const auto ticks=start_ticks(read_at(proc.value,"stat",4096));
 const auto uids=uid_values(read_at(proc.value,"status",8192)); const auto before=executable_at(proc.value); need(!before.error && uids[0]==getuid());
 const auto begin=std::chrono::steady_clock::now();
 for(int i=0;i<1000;++i) {
  need(!dead(pin.value)); need(start_ticks(read_at(proc.value,"stat",4096))==ticks);
  need(uid_values(read_at(proc.value,"status",8192))==uids); need(executable_at(proc.value).error==0);
 }
 const auto micros=std::chrono::duration_cast<std::chrono::microseconds>(std::chrono::steady_clock::now()-begin).count();
 byte(out.value,'D'); need(receive(in.value)=='D'); const auto denied=executable_at(proc.value);
 need(denied.error==EACCES || denied.error==EPERM); need(uid_values(read_at(proc.value,"status",8192))==uids);
 byte(out.value,'U'); need(receive(in.value)=='U'); need(executable_at(proc.value).error==0);
 byte(out.value,'E'); need(receive(in.value)=='R'); need(start_ticks(read_at(proc.value,"stat",4096))==ticks);
 byte(out.value,'S'); bool changed=false;
 const auto until=std::chrono::steady_clock::now()+std::chrono::seconds(3);
 while(std::chrono::steady_clock::now()<until && !dead(pin.value)) {
  const auto now=executable_at(proc.value);
  if(!now.error && now.text!=before.text) { changed=true; break; }
  usleep(1000);
 }
 need(changed && start_ticks(read_at(proc.value,"stat",4096))==ticks);
 need(kill(child.pid,SIGTERM)==0); child.reap(); need(dead(pin.value));
 // Use the held proc directory after reap; never resolve a recycled numeric PID.
 std::array<char,4096> gone{}; const auto n=readlinkat(proc.value,"exe",gone.data(),gone.size());
 need(n<0 && (errno==ENOENT || errno==ESRCH));
 rusage r{}; need(getrusage(RUSAGE_SELF,&r)==0);
 std::cout<<"{\"format\":\"hids.context-expansion-lab/1\",\"mode\":\"owned\",\"isolated\":true,\"sample_iterations\":1000,\"sampling_wall_us\":"<<micros
 <<",\"max_rss_kib\":"<<r.ru_maxrss<<",\"dumpability_denied_exe\":true,\"uid_readable_when_exe_denied\":true,\"repeated_exec_same_start\":true,\"changed_exe_same_start\":true,\"reaped_child_gone\":true,\"pidfd_reports_exit\":true,\"event_binding_claimed\":false}\n";
}
void lifetime_edge(const char* self,bool leader) {
 need(isolated()); signal(SIGCHLD,SIG_DFL); int command[2],ack[2];
 need(pipe2(command,O_CLOEXEC)==0 && pipe2(ack,O_CLOEXEC)==0);
 Child child; child.pid=fork(); need(child.pid>=0);
 if(child.pid==0) { close(command[1]); close(ack[0]); fixture(command[0],ack[1],self,1); _exit(5); }
 close(command[0]); close(ack[1]); Fd in{ack[0]},out{command[1]}; need(receive(in.value)=='R');
 Fd proc{open(base(child.pid).c_str(),O_PATH|O_DIRECTORY|O_CLOEXEC)}; need(proc.value>=0);
 Fd pin{static_cast<int>(syscall(SYS_pidfd_open,child.pid,0))}; need(pin.value>=0);
 if(leader) {
  byte(out.value,'L'); need(receive(in.value)=='L'); bool unavailable=false;
  const auto until=std::chrono::steady_clock::now()+std::chrono::seconds(2);
  while(std::chrono::steady_clock::now()<until) {
   std::array<char,4096> text{}; const auto n=readlinkat(proc.value,"exe",text.data(),text.size());
   if(n<0 && errno==ENOENT) { unavailable=true; break; }
   usleep(1000);
  }
  need(unavailable && !dead(pin.value));
 }
 byte(out.value,'X'); child.reap(); need(dead(pin.value));
 std::array<char,4096> text{}; const auto n=readlinkat(proc.value,"exe",text.data(),text.size());
 need(n<0 && (errno==ENOENT || errno==ESRCH));
 std::cout<<"{\"format\":\"hids.context-expansion-lab/1\",\"mode\":\""<<(leader?"leader_exit":"quick_exit")
 <<"\",\"isolated\":true,\"anchored_proc_refuses_after_reap\":true,\"pidfd_reports_exit\":true,\"leader_exe_unavailable_with_worker_alive\":"
 <<(leader?"true":"false")<<",\"event_binding_claimed\":false}\n";
}
void nonleader_exec(const char* self) {
 need(isolated()); signal(SIGCHLD,SIG_DFL); int command[2],ack[2];
 need(pipe2(command,O_CLOEXEC)==0 && pipe2(ack,O_CLOEXEC)==0);
 Child child; child.pid=fork(); need(child.pid>=0);
 if(child.pid==0) {
  close(command[1]); close(ack[0]);
  need(fcntl(command[0],F_SETFD,0)==0 && fcntl(ack[1],F_SETFD,0)==0);
  fixture(command[0],ack[1],self,1); _exit(5);
 }
 close(command[0]); close(ack[1]); Fd in{ack[0]},out{command[1]}; need(receive(in.value)=='R');
 Fd proc{open(base(child.pid).c_str(),O_PATH|O_DIRECTORY|O_CLOEXEC)}; need(proc.value>=0);
 Fd pin{static_cast<int>(syscall(SYS_pidfd_open,child.pid,0))}; need(pin.value>=0);
 const auto before=start_ticks(read_at(proc.value,"stat",4096));
 byte(out.value,'N'); const auto worker_tid=receive_id(in.value); need(worker_tid!=child.pid);
 need(receive(in.value)=='R' && !dead(pin.value));
 const auto text=read_at(proc.value,"stat",4096);
 need(number(text.substr(0,text.find(' ')))==static_cast<uint64_t>(child.pid));
 const bool same=start_ticks(text)==before;
 byte(out.value,'X'); child.reap(); need(dead(pin.value));
 std::cout<<"{\"format\":\"hids.context-expansion-lab/1\",\"mode\":\"nonleader_exec\",\"isolated\":true,\"worker_tid_differed\":true,\"post_exec_tgid_retained\":true,\"start_ticks_unchanged\":"<<(same?"true":"false")<<",\"reaped\":true,\"event_binding_claimed\":false}\n";
}
void reparenting() {
 need(isolated()); signal(SIGCHLD,SIG_DFL); need(prctl(PR_SET_CHILD_SUBREAPER,1,0,0,0)==0);
 int command[2],ack[2]; need(pipe2(command,O_CLOEXEC)==0 && pipe2(ack,O_CLOEXEC)==0);
 const auto controller=getpid(); Child parent,descendant; parent.pid=fork(); need(parent.pid>=0);
 if(parent.pid==0) {
  close(command[1]); close(ack[0]); const auto original=getpid(); const auto child=fork(); need(child>=0);
  if(child==0) {
   need(getppid()==original); send_id(ack[1],getpid()); send_id(ack[1],getppid());
   const auto until=std::chrono::steady_clock::now()+std::chrono::seconds(3);
   while(getppid()==original && std::chrono::steady_clock::now()<until) usleep(1000);
   need(getppid()==controller); send_id(ack[1],getppid()); need(receive(command[0])=='X'); _exit(0);
  }
  need(receive(command[0])=='X'); _exit(0);
 }
 close(command[0]); close(ack[1]); Fd in{ack[0]},out{command[1]};
 descendant.pid=receive_id(in.value); need(receive_id(in.value)==parent.pid);
 Fd proc{open(base(descendant.pid).c_str(),O_PATH|O_DIRECTORY|O_CLOEXEC)}; need(proc.value>=0);
 const auto ticks=start_ticks(read_at(proc.value,"stat",4096));
 Fd pin{static_cast<int>(syscall(SYS_pidfd_open,descendant.pid,0))}; need(pin.value>=0);
 byte(out.value,'X'); parent.reap(); need(receive_id(in.value)==controller && !dead(pin.value));
 need(start_ticks(read_at(proc.value,"stat",4096))==ticks);
 byte(out.value,'X'); descendant.reap(); need(dead(pin.value));
 need(prctl(PR_SET_CHILD_SUBREAPER,0,0,0,0)==0);
 std::cout<<"{\"format\":\"hids.context-expansion-lab/1\",\"mode\":\"reparenting\",\"isolated\":true,\"parent_changed_same_start\":true,\"adopted_fixture_reaped\":true,\"event_binding_claimed\":false}\n";
}
template<size_t N> struct Queue {
 std::array<uint64_t,N> slots{}; std::atomic<size_t> head{0},tail{0};
 bool push(uint64_t value) { const auto h=head.load(); if(h-tail.load()==N) return false; slots[h%N]=value; head.store(h+1); return true; }
 bool pop(uint64_t& value) { const auto t=tail.load(); if(t==head.load()) return false; value=slots[t%N]; tail.store(t+1); return true; }
};
void pressure(const char* self,bool context) {
 need(isolated()); signal(SIGCHLD,SIG_DFL); int command[2],ack[2];
 need(pipe2(command,O_CLOEXEC)==0 && pipe2(ack,O_CLOEXEC)==0);
 Child child; child.pid=fork(); need(child.pid>=0);
 if(child.pid==0) { close(command[1]); close(ack[0]); fixture(command[0],ack[1],self,1); _exit(5); }
 close(command[0]); close(ack[1]); Fd in{ack[0]},out{command[1]}; need(receive(in.value)=='R');
 Queue<256> lifecycle; Queue<32> samples; std::atomic<bool> produced{false},consumed{false},failed{false};
 uint64_t admitted=0,rejected=0,processed=0,requested=0,sample_rejected=0,completed=0;
 Fd proc{open(base(child.pid).c_str(),O_PATH|O_DIRECTORY|O_CLOEXEC)}; need(proc.value>=0);
 const auto ticks=start_ticks(read_at(proc.value,"stat",4096));
 const auto begin=std::chrono::steady_clock::now(); rusage before{}; need(getrusage(RUSAGE_SELF,&before)==0);
 {
  std::jthread sampler([&](std::stop_token stop) {
   if(!context) return;
   uint64_t value=0;
   try {
    while(!stop.stop_requested()) {
     if(samples.pop(value)) {
      need(start_ticks(read_at(proc.value,"stat",4096))==ticks);
      uid_values(read_at(proc.value,"status",8192)); need(executable_at(proc.value).error==0);
      ++completed; usleep(2000); // Deliberately slow optional sampling.
     } else if(consumed.load()) break;
     else std::this_thread::yield();
    }
   } catch(...) { failed.store(true); }
  });
  std::jthread consumer([&](std::stop_token stop) {
   uint64_t value=0;
   while(!stop.stop_requested()) {
    if(lifecycle.pop(value)) { ++processed; if(context) { ++requested; if(!samples.push(value)) ++sample_rejected; } }
    else if(produced.load()) break;
    else std::this_thread::yield();
   }
   consumed.store(true);
  });
  for(uint64_t i=0;i<1000;++i) { if(lifecycle.push(i)) ++admitted; else ++rejected; usleep(100); }
  produced.store(true); consumer.join(); sampler.join();
 }
 const auto elapsed=std::chrono::duration_cast<std::chrono::microseconds>(std::chrono::steady_clock::now()-begin).count();
 rusage after{}; need(getrusage(RUSAGE_SELF,&after)==0);
 const auto cpu=[](const rusage& r) { return (r.ru_utime.tv_sec+r.ru_stime.tv_sec)*1000000LL+r.ru_utime.tv_usec+r.ru_stime.tv_usec; };
 need(!failed.load() && admitted+rejected==1000 && processed==admitted && requested==completed+sample_rejected);
 if(context) need(completed>0 && sample_rejected>0); else need(completed==0 && sample_rejected==0);
 byte(out.value,'X'); child.reap();
 std::cout<<"{\"format\":\"hids.context-expansion-lab/1\",\"mode\":\"pressure\",\"isolated\":true,\"context_enabled\":"<<(context?"true":"false")
 <<",\"generated\":1000,\"lifecycle_processed\":"<<processed<<",\"lifecycle_rejected\":"<<rejected<<",\"context_requested\":"<<requested<<",\"context_completed\":"<<completed<<",\"context_rejected\":"<<sample_rejected<<",\"wall_us\":"<<elapsed<<",\"cpu_us\":"<<cpu(after)-cpu(before)<<",\"all_requests_accounted\":true,\"synthetic_only\":true,\"event_binding_claimed\":false}\n";
}
void io_faults() {
 need(isolated());
 Fd payload{static_cast<int>(syscall(SYS_memfd_create,"hids-ce1-payload",1))}; need(payload.value>=0);
 const std::array<char,4097> bytes{}; need(write(payload.value,bytes.data(),bytes.size())==static_cast<ssize_t>(bytes.size()));
 need(lseek(payload.value,0,SEEK_SET)==0); rejects([&]{read_bounded_fd(payload.value,4096);});
 need(lseek(payload.value,0,SEEK_SET)==0 && read_bounded_fd(payload.value,4097).size()==4097);
 const int before=open("/proc/self/status",O_RDONLY|O_CLOEXEC|O_NOFOLLOW); need(before>=0); close(before);
 bool allocation_failed=false; try {read_bounded("/proc/self/status",8192,true);} catch(const std::bad_alloc&) {allocation_failed=true;}
 const int after=open("/proc/self/status",O_RDONLY|O_CLOEXEC|O_NOFOLLOW); need(after>=0);
 need(allocation_failed && after==before); close(after);
 rejects([]{read_bounded_fd(-1,4096);});
 rlimit original{}; need(getrlimit(RLIMIT_NOFILE,&original)==0 && original.rlim_cur>=32);
 auto reduced=original; reduced.rlim_cur=32; need(setrlimit(RLIMIT_NOFILE,&reduced)==0);
 std::array<int,32> held{}; size_t count=0; bool exhausted=false;
 try {
  for(;count<held.size();++count) { const int fd=open("/dev/null",O_RDONLY|O_CLOEXEC); if(fd<0) { need(errno==EMFILE); exhausted=true; break; } held[count]=fd; }
  need(exhausted); rejects([]{read_bounded("/proc/self/status",8192);});
 } catch(...) { for(size_t i=0;i<count;++i) close(held[i]); setrlimit(RLIMIT_NOFILE,&original); throw; }
 for(size_t i=0;i<count;++i) { close(held[i]); }
 need(setrlimit(RLIMIT_NOFILE,&original)==0);
 uid_values(read_bounded("/proc/self/status",8192));
 int channel[2]; need(pipe2(channel,O_CLOEXEC)==0); Fd reader{channel[0]},writer{channel[1]};
 std::atomic<bool> started{false},cancelled{false},finished{false},failed{false};
 std::jthread blocked([&] {
  started.store(true); try { need(read_bounded_fd(reader.value,4096).empty()); } catch(...) { failed.store(true); }
  finished.store(true);
 });
 while(!started.load()) std::this_thread::yield();
 cancelled.store(true); usleep(5000); const bool still_waiting=!finished.load();
 close(writer.value); writer.value=-1; blocked.join();
 need(cancelled.load() && still_waiting && finished.load() && !failed.load());
 std::cout<<"{\"format\":\"hids.context-expansion-lab/1\",\"mode\":\"io_faults\",\"isolated\":true,\"oversize_refused\":true,\"exact_cap_accepted\":true,\"allocation_fault_descriptor_closed\":true,\"invalid_fd_refused\":true,\"fd_exhaustion_recovered\":true,\"cancel_flag_did_not_interrupt_blocking_read\":true,\"controlled_pipe_closed_and_joined\":true,\"event_binding_claimed\":false}\n";
}
}
int main(int argc,char** argv) {
 try {
  signal(SIGPIPE,SIG_IGN);
  if(argc==2 && std::string(argv[1])=="--offline") offline();
  else if(argc==2 && std::string(argv[1])=="--binding-model") binding_model();
  else if(argc==2 && std::string(argv[1])=="--owned") live(argv[0]);
  else if(argc==2 && std::string(argv[1])=="--quick-exit") lifetime_edge(argv[0],false);
  else if(argc==2 && std::string(argv[1])=="--leader-exit") lifetime_edge(argv[0],true);
  else if(argc==2 && std::string(argv[1])=="--nonleader-exec") nonleader_exec(argv[0]);
  else if(argc==2 && std::string(argv[1])=="--reparenting") reparenting();
  else if(argc==2 && std::string(argv[1])=="--pressure-off") pressure(argv[0],false);
  else if(argc==2 && std::string(argv[1])=="--pressure-on") pressure(argv[0],true);
  else if(argc==2 && std::string(argv[1])=="--io-faults") io_faults();
  else if(argc==5 && std::string(argv[1])=="--fixture" && std::string(argv[4])=="2") {
   need(isolated()); const auto in=number(argv[2]),out=number(argv[3]);
   need(in<=INT32_MAX && out<=INT32_MAX); fixture(static_cast<int>(in),static_cast<int>(out),argv[0],2);
  }
  else return 2;
  return 0;
 } catch(...) { std::cerr<<"Controlled context expansion probe failed\n"; return 1; }
}
