/* Sample contacts without serial I/O in the acquisition path. State bits:
 * bit 1 LEFT/PE9, bit 0 RIGHT/PE11, bit 2 switch/PD14; 1 means open.
 * Existing CubeMX sense pins are inputs. Pull-ups are a runtime persona only;
 * stopping restores their generated no-pull configuration. No output drives.
 */
#include "encoder_monitor.h"
#include "main.h"
#include "tim.h"
#include <stdio.h>

#define EVENT_CAPACITY 2048U
#define SAMPLE_INTERVAL_US 100U
typedef struct { uint32_t time_us; uint8_t state; } ContactEvent;
static ContactEvent events[EVENT_CAPACITY];
static uint32_t head, tail, lost, started_us, last_sample_us, end_ms, max_gap_us;
static uint8_t last_state;
static bool active;

static void input_pulls(uint32_t pull) {
  GPIO_InitTypeDef gpio={0};
  gpio.Mode=GPIO_MODE_INPUT; gpio.Pull=pull;
  gpio.Pin=SENSE_PTT_Pin|SENSE_PTT_LED_Pin; HAL_GPIO_Init(GPIOE,&gpio);
  gpio.Pin=SENSE_BYPASS_LED_Pin; HAL_GPIO_Init(GPIOD,&gpio);
}
static uint8_t contacts(void) {
  /* Read both quadrature channels in one port snapshot. */
  uint32_t rotation=GPIOE->IDR;
  return ((rotation&SENSE_PTT_Pin)?2U:0U) |
         ((rotation&SENSE_PTT_LED_Pin)?1U:0U) |
         ((GPIOD->IDR&SENSE_BYPASS_LED_Pin)?4U:0U);
}
static void record(uint32_t at, uint8_t state) {
  if (head-tail==EVENT_CAPACITY) { ++lost; return; }
  events[head%EVENT_CAPACITY]=(ContactEvent){at,state}; ++head;
}
bool EncoderMonitor_Active(void) { return active; }
void EncoderMonitor_Start(uint32_t duration_ms) {
  input_pulls(GPIO_PULLUP); HAL_Delay(2);
  head=tail=lost=max_gap_us=0;
  started_us=last_sample_us=__HAL_TIM_GET_COUNTER(&htim2);
  end_ms=HAL_GetTick()+duration_ms;
  last_state=contacts(); record(0,last_state); active=true;
}
void EncoderMonitor_Stop(void) { active=false; input_pulls(GPIO_NOPULL); }
void EncoderMonitor_Poll(void) {
  if (!active) return;
  uint32_t now=__HAL_TIM_GET_COUNTER(&htim2), gap=now-last_sample_us;
  if (gap>=SAMPLE_INTERVAL_US) {
    last_sample_us=now; if (gap>max_gap_us) max_gap_us=gap;
    uint8_t state=contacts();
    if (state!=last_state) { record(now-started_us,state); last_state=state; }
  }
  if ((int32_t)(HAL_GetTick()-end_ms)>=0) EncoderMonitor_Stop();
}
void EncoderMonitor_Status(char *text, size_t size) {
  snprintf(text,size,"ENC active=%u state=%u queued=%lu lost=%lu max_gap_us=%lu sample_us=100\n",
    active,last_state,(unsigned long)(head-tail),(unsigned long)lost,(unsigned long)max_gap_us);
}
void EncoderMonitor_Events(char *text, size_t size) {
  unsigned count=(head-tail>8)?8:(unsigned)(head-tail);
  int n=snprintf(text,size,"ENC_EVENTS count=%u",count);
  for (unsigned i=0;i<count && n>0 && (size_t)n<size;++i) {
    ContactEvent e=events[(tail+i)%EVENT_CAPACITY];
    n+=snprintf(text+n,size-(size_t)n," %lu:%u",(unsigned long)e.time_us,e.state);
  }
  if (n>0 && (size_t)n+1<size) { text[n++]='\n'; text[n]=0; tail+=count; }
}
