#pragma once
#include "hids/pilot/contract.hpp"
#include <cstdint>
namespace hids::context {
using Json=pilot::Json;
inline constexpr const char* version="process.context/0.1.0";
inline constexpr const char* profile="linux.proc.sample/1";
inline constexpr std::size_t request_limit=1024,result_limit=16384;
inline constexpr std::uint64_t age_ns=250000000,budget_ns=20000000;
void scope(const Json&,std::string_view mode);
void request(const Json&,const Json&,std::string_view mode);
void validate(const Json&,const Json&,std::string_view mode);
std::uint64_t decimal(const Json&);
Json executable_value(std::string_view);
std::string executable_bytes(const Json&);
std::uint64_t monotonic_ns();
}
