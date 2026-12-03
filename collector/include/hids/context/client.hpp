#pragma once
#include "hids/context/contract.hpp"
#include <functional>
namespace hids::context {
int connect_once(const std::string&,unsigned);
class Emitter {
 int fd_=-1;Json source_;unsigned reader_=0,backend_=0;
 std::string pending_;std::uint64_t tokens_=32000000000ULL,updated_=0;
 std::uint32_t rate_rejected_=0,queue_rejected_=0;std::uint64_t reported_=0;
 void flush();
 public:
 Emitter()=default;~Emitter();
 Emitter(const Emitter&)=delete;Emitter& operator=(const Emitter&)=delete;
 void initialize(const Json& lifecycle) noexcept;
 void observe(const Json&) noexcept;
 void tick() noexcept;
 void disable() noexcept;
};
}
