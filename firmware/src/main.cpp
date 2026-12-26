#include <Arduino.h>
#include "pulse.h"
Pulse pulse;
void setup(){ digitalWrite(D2,LOW); pinMode(D2,OUTPUT); Serial.begin(115200); }
void loop(){
 pulse.update(micros());
 digitalWrite(D2,pulse.high?HIGH:LOW);
 // Leave queued bytes in CDC while pulse/recovery active; no unsolicited response.
 if(pulse.state==Pulse::Idle && Serial.available()){
  pulse.accept((char)Serial.read(),micros());
  digitalWrite(D2,pulse.high?HIGH:LOW);
 }
}
