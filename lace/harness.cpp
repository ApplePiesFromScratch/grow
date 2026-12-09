// Runs lace.ino's own ground_begin() and latch() on the desk and prints the whole state.
#define NO_PACE
#include <stdio.h>
#include <stdlib.h>
#include "lace_desk.cpp"   // lace.ino, copied by tools/lace_check.py
int main(int argc, char **argv) {
  long n = argc > 1 ? atol(argv[1]) : 3000;
  ground_begin();
  for (long i = 0; i < n; i++) latch();
  printf("laid %u forgot %u cursor %u facc %u scatter %u\n", laid, forgot, cursor, facc, pc_scatter_state);
  printf("heads");
  for (int k = 0; k < NK; k++) printf(" %u,%u,%u", kx[k], ky[k], kh[k]);
  printf("\nglass ");
  for (int i = 0; i < 1024; i++) printf("%02x", pc_frame[i]);
  printf("\n");
  return 0;
}
