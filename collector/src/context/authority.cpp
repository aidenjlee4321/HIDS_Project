#include "hids/context/authority.hpp"
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>
#include <filesystem>
namespace hids::context {
namespace {
void need(bool b){if(!b)throw pilot::Invalid("context_authority_refused");}
void parents(const std::string& path){
 const std::filesystem::path p(path);need(p.is_absolute()&&p.lexically_normal()==p);
 for(auto parent=p.parent_path();!parent.empty();parent=parent==parent.root_path()?std::filesystem::path{}:parent.parent_path()){
  struct stat s{};need(::lstat(parent.c_str(),&s)==0&&S_ISDIR(s.st_mode)&&s.st_uid==0&&!(s.st_mode&0022));
 }
}
std::string raw_file(const std::string& path,std::size_t limit,int mode=-1){
 const int fd=::open(path.c_str(),O_RDONLY|O_CLOEXEC|O_NOFOLLOW|O_NONBLOCK);need(fd>=0);
 try{
  struct stat s{};need(::fstat(fd,&s)==0&&S_ISREG(s.st_mode)&&s.st_uid==0&&s.st_nlink==1&&!(s.st_mode&0022)&&s.st_size>0&&static_cast<std::uint64_t>(s.st_size)<=limit);
  need(mode<0||(s.st_mode&0777)==static_cast<unsigned>(mode));
  std::string raw;char buffer[1024];ssize_t n;
  while((n=::read(fd,buffer,sizeof(buffer)))>0){raw.append(buffer,static_cast<std::size_t>(n));need(raw.size()<=limit);}
  need(n==0&&raw.size()==static_cast<std::size_t>(s.st_size));::close(fd);return raw;
 }catch(...){::close(fd);throw;}
}
}
Json trusted(const std::string& path,std::size_t limit){
 parents(path);return pilot::parse(raw_file(path,limit),limit);
}
void authority(const Json& source,unsigned reader_uid,unsigned backend_uid){
 scope(source,"live");need(reader_uid>0&&backend_uid>0&&reader_uid!=backend_uid);
 // Only invariant configuration is serialized here. Every check reopens BOTH
 // current grant paths; no grant bytes, descriptor or validity is cached.
 // The sole root writer already emits exactly this canonical JSON encoding.
 parents("/run/hids/context/reader.authority.json");
 const std::string suffix="\",\"source\":"+source.dump()+",\"version\":1}";
 std::uint64_t deadline=0;unsigned index=0;
 for(const auto* name:{"reader.authority.json","backend.authority.json"}){
  const std::string path=std::string("/run/hids/context/")+name;
  const auto raw=raw_file(path,4096,0444);
  const std::string prefix="{\"authorized_uid\":"+std::to_string(index==0?reader_uid:backend_uid)+",\"expires_ns\":\"";
  need(raw.size()>prefix.size()+suffix.size()&&raw.starts_with(prefix)&&raw.ends_with(suffix));
  const auto text=raw.substr(prefix.size(),raw.size()-prefix.size()-suffix.size());
  const auto expires=decimal(Json(text)),now=monotonic_ns();need(expires>now&&expires-now<=1800000000000ULL);
  if(index)need(deadline==expires);else deadline=expires;++index;
 }
 const int fd=::open("/proc/sys/kernel/random/boot_id",O_RDONLY|O_CLOEXEC|O_NOFOLLOW);need(fd>=0);
 char raw[64]{};const auto n=::read(fd,raw,sizeof(raw));::close(fd);need(n==37&&raw[36]=='\n'&&source["boot_id"]==std::string(raw,36));
}
}
