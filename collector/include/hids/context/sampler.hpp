#pragma once
#include "hids/context/contract.hpp"
#include <array>
#include <functional>
#include <memory>
namespace hids::context {
struct Reading { std::string bytes; int error=0; };
// Only this fixed interface is available to the sampler; no caller-supplied paths.
struct Target {
 virtual ~Target()=default;
 virtual Reading stat()=0;
 virtual Reading status()=0;
 virtual Reading executable()=0;
};
struct SamplerIo {
 virtual ~SamplerIo()=default;
 virtual std::uint64_t now()=0;
 virtual std::string utc()=0;
 virtual long frequency()=0;
 virtual std::unique_ptr<Target> open(int)=0;
};
struct ProcIo final:SamplerIo {
 std::uint64_t now() override;
 std::string utc() override;
 long frequency() override;
 std::unique_ptr<Target> open(int) override;
};
std::uint64_t start_ticks(std::string_view,int);
std::array<std::uint32_t,2> uid_values(std::string_view);
Json sample(const Json&,const Json&,std::string_view,SamplerIo&,const std::function<void()>& authority);
}
