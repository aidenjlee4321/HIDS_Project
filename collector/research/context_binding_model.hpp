// Pure CE-1 research model. No OS reads, product schema or event association grant.
#pragma once
#include <cstdint>

namespace hids_context_lab {
struct Witness {
 uint64_t boot, namespace_id, pid, start_ticks, executable_token, uid;
 bool alive;
};
enum class State { exited, identity_changed, attributes_changed, stable_sample };
inline State classify(const Witness& before,const Witness& after) {
 if(!before.alive || !after.alive) return State::exited;
 if(before.boot!=after.boot || before.namespace_id!=after.namespace_id || before.pid!=after.pid || before.start_ticks!=after.start_ticks)
  return State::identity_changed;
 if(before.executable_token!=after.executable_token || before.uid!=after.uid) return State::attributes_changed;
 return State::stable_sample;
}
struct Assessment {
 State sample_state;
 // No historical event identity witness is available to this model. Even an
 // internally consistent sample cannot prove an earlier event/sample association.
 bool historical_event_association;
};
inline Assessment assess(const Witness& before,const Witness& after) {
 return {classify(before,after),false};
}
}
