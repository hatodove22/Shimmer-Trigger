#include "../firmware/src/pulse.h"
#include <assert.h>
#include <stdio.h>
int main(){
 Pulse p; assert(!p.high); assert(!p.accept('0',500));
 assert(p.accept('1',1000)); assert(p.high); p.update(100999); assert(p.high); p.update(101000); assert(!p.high);
 assert(!p.accept('1',101000)); p.update(140999); assert(p.state==Pulse::Recovery); p.update(141000); assert(p.accept('1',141000)); p.update(241000); assert(!p.high);
 Pulse q; assert(q.accept('1',0xFFFFFF00)); q.update(uint32_t(0xFFFFFF00+99999)); assert(q.high);q.update(uint32_t(0xFFFFFF00+100000)); assert(!q.high);
 puts("PASS: idle, ignored byte, 100ms, 40ms separation, consecutive trigger, uint32 wrap");
}
