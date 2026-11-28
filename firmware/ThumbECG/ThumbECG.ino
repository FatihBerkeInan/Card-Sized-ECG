/* ATmega328P-AU, 12 MHz crystal divided by 8 = F_CPU 1.5 MHz.
   Upload using 3V ISP. LFUSE=0x7F, HFUSE=0xD9, EFUSE=0xFD.
   Disconnect programmer and every test lead BEFORE touching electrodes.
   Prototype signal indicator. Motion can cause false detections.
*/
#include <Arduino.h>
#include <avr/interrupt.h>
#include <avr/sleep.h>
#include "Detector.h"
#if F_CPU != 1500000UL
#error "Build for 1.5 MHz CPU, not Uno 16 MHz"
#endif
const uint8_t LED_PIN=8, LEADS_OFF_PIN=3;
volatile bool sampleDue=false;
volatile uint16_t missedTicks=0;
Detector detector;
uint32_t sampleIndex=0;
uint8_t ledTicks=0, stableTicks=0;
bool connected=false;
ISR(TIMER1_COMPA_vect) {
  if(sampleDue) ++missedTicks;
  sampleDue=true;
}
void setup() {
  pinMode(LED_PIN,OUTPUT);digitalWrite(LED_PIN,LOW);
  pinMode(LEADS_OFF_PIN,INPUT); // AD8232 LOD+ high means contact lost in AC mode.
  analogReference(DEFAULT);
  // 1.5 MHz /16 = 93.75 kHz ADC clock. A0 is dedicated to ECG.
  ADCSRA=(ADCSRA & ~7) | _BV(ADPS2);
  DIDR0=_BV(ADC0D)|_BV(ADC1D);
  // Reduce unused peripherals; Timer1 and ADC remain active.
  PRR|=_BV(PRTWI)|_BV(PRSPI)|_BV(PRUSART0)|_BV(PRTIM2);
  cli();TCCR1A=0;TCCR1B=_BV(WGM12)|_BV(CS11);OCR1A=749;
  TCNT1=0;TIMSK1=_BV(OCIE1A);sei();
  set_sleep_mode(SLEEP_MODE_IDLE);
}
void loop() {
  cli();bool ready=sampleDue;sampleDue=false;
  if(!ready){sleep_enable();sei();sleep_cpu();sleep_disable();return;}
  sei();++sampleIndex;
  const bool off=digitalRead(LEADS_OFF_PIN);
  if(off) {
    stableTicks=0;connected=false;ledTicks=0;detector.reset();
    digitalWrite(LED_PIN,LOW);return;
  }
  if(!connected) {
    if(++stableTicks<125)return; // 500 ms debounce, then detector has 4 s settling interval.
    connected=true;detector.reset();
  }
  uint16_t adc=analogRead(A0);
  if(detector.update(adc))ledTicks=13; // 52 ms, triggered by measured QRS, never a free-running blink.
  digitalWrite(LED_PIN,ledTicks ? HIGH : LOW);
  if(ledTicks)--ledTicks;
}
