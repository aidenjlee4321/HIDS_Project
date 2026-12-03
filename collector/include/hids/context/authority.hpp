#pragma once
#include "hids/context/contract.hpp"
namespace hids::context {
Json trusted(const std::string&,std::size_t limit=16384);
void authority(const Json&,unsigned reader_uid,unsigned backend_uid);
}
