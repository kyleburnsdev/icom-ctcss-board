#ifndef ENCODER_MONITOR_H
#define ENCODER_MONITOR_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
/* Runtime input-only persona on the three existing sense inputs. */
bool EncoderMonitor_Active(void);
void EncoderMonitor_Start(uint32_t duration_ms);
void EncoderMonitor_Stop(void);
void EncoderMonitor_Poll(void);
void EncoderMonitor_Status(char *text, size_t size);
void EncoderMonitor_Events(char *text, size_t size);
#endif
