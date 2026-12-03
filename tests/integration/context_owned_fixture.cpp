// Controlled native workload only. Start before collection, then create one
// future child without a Python/setpriv exec racing the proc lookup.
#include <cerrno>
#include <csignal>
#include <iostream>
#include <string>
#include <fcntl.h>
#include <sys/prctl.h>
#include <sys/wait.h>
#include <unistd.h>
namespace {
pid_t child=-1;int control=-1;
bool finish(){
 if(child<0)return true;
 if(control>=0){::close(control);control=-1;}
 if(::kill(child,SIGTERM)<0&&errno!=ESRCH)return false;
 int status{};pid_t value;do{value=::waitpid(child,&status,0);}while(value<0&&errno==EINTR);
 child=-1;return value>0;
}
}
int main(){
 if(::getuid()==0||::getuid()!=::geteuid()||::prctl(PR_GET_NO_NEW_PRIVS,0,0,0,0)!=1)return 2;
 const auto owner=::getppid();
 if(::prctl(PR_SET_PDEATHSIG,SIGTERM)<0||::getppid()!=owner||std::signal(SIGPIPE,SIG_IGN)==SIG_ERR)return 2;
 std::cout<<"ready"<<std::endl;std::string line;int result=0;
 while(std::getline(std::cin,line)){
  if(line=="fork"){
   if(child>=0){result=2;break;}
   int pipe[2];if(::pipe2(pipe,O_CLOEXEC)<0){result=2;break;}
   const auto parent=::getpid();child=::fork();
   if(child<0){::close(pipe[0]);::close(pipe[1]);result=2;break;}
   if(child==0){
    if(::prctl(PR_SET_PDEATHSIG,SIGTERM)<0||::getppid()!=parent)::_exit(125);
    ::close(pipe[1]);::close(STDIN_FILENO);::close(STDOUT_FILENO);::close(STDERR_FILENO);
    char command{};ssize_t n;do{n=::read(pipe[0],&command,1);}while(n<0&&errno==EINTR);
    ::close(pipe[0]);
    if(n==1&&command=='s')::execl("/usr/bin/sleep","sleep","60",static_cast<char*>(nullptr));
    if(n==1&&command=='t')::execl("/usr/bin/true","true",static_cast<char*>(nullptr));
    ::_exit(n==0?0:127);
   }
   ::close(pipe[0]);control=pipe[1];std::cout<<child<<std::endl;
  }else if(line=="sleep"||line=="true"){
   if(child<0||control<0){result=2;break;}
   const char command=line=="sleep"?'s':'t';
   if(::write(control,&command,1)!=1){result=2;break;}
   ::close(control);control=-1;std::cout<<"exec_requested"<<std::endl;
  }else if(line=="stop"){
   if(!finish()){result=2;break;}std::cout<<"stopped"<<std::endl;
  }else if(line=="quit")break;
  else {result=2;break;}
 }
 if(!finish())result=2;
 return result;
}
