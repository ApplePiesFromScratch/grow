/* desk stub: only what lace.ino touches outside its own desk branch */
#pragma once
#include <stdint.h>
#define A0 14
#define A1 15
#define INPUT_PULLUP 2
static inline void pinMode(int, int) {}
static inline int analogRead(int) { return 512; }
static inline int digitalRead(int) { return 1; }
