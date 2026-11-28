#pragma once
#include <stdint.h>
struct Detector {
  float base=0,low=0,prev=0,energy=0,peak=0,old=0,older=0;
  uint32_t ticks=0,last=0;
  uint8_t saturation=0;
  void reset(){base=low=prev=energy=peak=old=older=0;ticks=last=0;saturation=0;}
  bool update(uint16_t adc) {
    if(ticks==0)base=adc;
    ++ticks;
    base+=.11809f*(adc-base);
    float high=adc-base;
    low+=.312f*(high-low);
    float slope=low-prev;prev=low;
    energy+=.04877f*(slope*slope-energy);
    if(adc<45 || adc>978)saturation=125;
    if(saturation)--saturation;
    peak*=.997f;if(energy>peak)peak=energy;
    float threshold=.30f*peak;
    if(threshold<.8f)threshold=.8f;
    bool local=old>=older && old>energy,beat=false;
    if(ticks>1000 && !saturation && local && old>threshold && (ticks-last)>75) {
      last=ticks;beat=true;
    }
    older=old;old=energy;return beat;
  }
};
