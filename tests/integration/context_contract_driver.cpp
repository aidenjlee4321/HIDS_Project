// Synthetic cross-language validator only; never samples or emits native data.
#include "hids/context/contract.hpp"
#include <iostream>
int main(){
 std::string line;
 while(std::getline(std::cin,line)){
  try{
   const auto test=hids::pilot::parse(line,32768);
   if(!test.is_object()||test.size()!=3)throw hids::pilot::Invalid();
   if(test.at("operation")=="request")hids::context::request(test.at("value"),test.at("source"),"synthetic");
   else if(test.at("operation")=="sample")hids::context::validate(test.at("value"),test.at("source"),"synthetic");
   else throw hids::pilot::Invalid();
   std::cout<<"{\"accepted\":true}\n";
  }catch(...){std::cout<<"{\"accepted\":false}\n";}
 }
}
