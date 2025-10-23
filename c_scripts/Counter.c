/* 
 * Generated C code for CBD model: Counter
 *
 * This code was automatically generated from a pyCBD model.
 *
 * Compilation: gcc -o cbd_sim cbd_sim.c -lm
 * Usage: ./cbd_sim [num_iterations] [trace_file]
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

/* Configuration */
#define MAX_ITERATIONS 1000
#define HISTORY_SIZE 2
#define NUM_SIGNALS 4
/* CBD State Structure */
typedef struct {
    double signals[NUM_SIGNALS][HISTORY_SIZE];  /* Signal values with history */
    int current_idx;      /* Ring buffer index for current values */
    int iteration;        /* Current iteration number */
} CBDState;
/* Initialize CBD state */
void cbd_init(CBDState* state) {
    state->current_idx = 0;
    state->iteration = 0;

    /* Initialize all signals to 0.0 */
    for (int i = 0; i < NUM_SIGNALS; i++) {
        for (int j = 0; j < HISTORY_SIZE; j++) {
            state->signals[i][j] = 0.0;
        }
    }
}
/* Execute one simulation step */
void cbd_step_0(CBDState* state) {
    /* Compute blocks in dependency order */
    /* Block: const2 (ConstantBlock) */
    state->signals[2][state->current_idx] = 0;
    /* Block: const1 (ConstantBlock) */
    state->signals[0][state->current_idx] = 1;
    /* Block: delay (DelayBlock) */
    if (state->iteration == 0) {
        state->signals[3][state->current_idx] = state->signals[2][state->current_idx];
    } else {
        state->signals[3][state->current_idx] = state->signals[1][(state->current_idx + HISTORY_SIZE - 1) % HISTORY_SIZE];
    }
    /* Block: adder (AdderBlock) */
    state->signals[1][state->current_idx] =state->signals[0][state->current_idx] + state->signals[3][state->current_idx];

    /* Update iteration */
    state->iteration++;
}
/* Execute one simulation step */
void cbd_step(CBDState* state) {
    /* Compute blocks in dependency order */
    /* Block: delay (DelayBlock) */
    if (state->iteration == 0) {
        state->signals[3][state->current_idx] = state->signals[2][state->current_idx];
    } else {
        state->signals[3][state->current_idx] = state->signals[1][(state->current_idx + HISTORY_SIZE - 1) % HISTORY_SIZE];
    }
    /* Block: const1 (ConstantBlock) */
    state->signals[0][state->current_idx] = 1;
    /* Block: adder (AdderBlock) */
    state->signals[1][state->current_idx] =state->signals[0][state->current_idx] + state->signals[3][state->current_idx];

    /* Update iteration */
    state->iteration++;
}
/* Main simulation function */
int main(int argc, char* argv[]) {
    /* Parse command line arguments */
    int num_iterations = MAX_ITERATIONS;
    FILE* trace_file = NULL;

    if (argc > 1) num_iterations = atoi(argv[1]);
    if (argc > 2) {
        trace_file = fopen(argv[2], "w");
        if (!trace_file) {
            fprintf(stderr, "Error: Cannot open trace file '%s'\n", argv[3]);
            return 1;
        }
    } else {
        trace_file = stdout;
    }

    /* Initialize CBD state */
    CBDState state;
    cbd_init(&state);

    /* Write CSV header */
    fprintf(trace_file, "iteration,adder_OUT1,const1_OUT1,const2_OUT1,delay_OUT1\n");

    /* Simulation loop */
    for (int iter = 0; iter < num_iterations; iter++) {
        /* Execute one step */
        if (iter == 0) {
            cbd_step_0(&state);
        } else {
            cbd_step(&state);
        }

        /* Write trace data */
        fprintf(trace_file, "%d", state.iteration);
        fprintf(trace_file, ",%f", state.signals[1][state.current_idx]);
        fprintf(trace_file, ",%f", state.signals[0][state.current_idx]);
        fprintf(trace_file, ",%f", state.signals[2][state.current_idx]);
        fprintf(trace_file, ",%f", state.signals[3][state.current_idx]);
        fprintf(trace_file, "\n");

        /* Advance ring buffer */
        state.current_idx = (state.current_idx + 1) % HISTORY_SIZE;
    }

    /* Cleanup */
    if (trace_file != stdout) {
        fclose(trace_file);
    }

    printf("Simulation complete: %d iterations\n", num_iterations);
    return 0;
}