#pragma once
#include <stdint.h>
struct Pulse {
 static constexpr uint32_t Width=100000, Gap=40000;
 enum State { Idle, Active, Recovery } state=Idle;
 uint32_t start=0;
 bool high=false;
 void update(uint32_t now) {
  if (state==Active && uint32_t(now-start)>=Width) {
    high=false; state=Recovery; start=now;
  }
  if (state==Recovery && uint32_t(now-start)>=Gap) state=Idle;
 }
 bool accept(char c,uint32_t now) {
  if(state!=Idle || c!='1') return false;
  state=Active; start=now; high=true; return true;
 }
};
