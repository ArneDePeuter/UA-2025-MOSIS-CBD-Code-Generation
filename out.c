/* 
 * Generated C code for CBD model: ExampleCBD
 *
 * This code was automatically generated from a pyCBD model.
 *
 * Compilation: gcc -o cbd_sim cbd_sim.c -lm
 * Usage: ./cbd_sim [num_iterations] [delta_t] [trace_file]
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

/* Configuration */
#define MAX_ITERATIONS 1000
#define DEFAULT_DELTA_T 1.0
#define HISTORY_SIZE 2
#define NUM_SIGNALS 6

/* CBD State Structure */
typedef struct {
    double signals[NUM_SIGNALS][HISTORY_SIZE];  /* Signal values with history */
    int current_idx;      /* Ring buffer index for current values */
    double time;          /* Current simulation time */
    double delta_t;       /* Time step size */
    int iteration;        /* Current iteration number */
} CBDState;

/* Initialize CBD state */
void cbd_init(CBDState* state, double delta_t) {
    state->current_idx = 0;
    state->time = 0.0;
    state->delta_t = delta_t;
    state->iteration = 0;

    /* Initialize all signals to 0.0 */
    for (int i = 0; i < NUM_SIGNALS; i++) {
        for (int j = 0; j < HISTORY_SIZE; j++) {
            state->signals[i][j] = 0.0;
        }
    }
}

/* Execute one simulation step */
void cbd_step(CBDState* state) {
    /* Compute blocks in dependency order */
    /* Block: AdditionCBD.Const1 (ConstantBlock) */
    state->signals[3][state->current_idx] = 2;
    /* Block: Const2 (ConstantBlock) */
    state->signals[0][state->current_idx] = 1;
    /* Block: AdditionCBD.Const2 (ConstantBlock) */
    state->signals[4][state->current_idx] = 3;
    /* Block: AdditionCBD.Adder (AdderBlock) */
    state->signals[5][state->current_idx] =state->signals[3][state->current_idx] + state->signals[4][state->current_idx];
    /* Block: Delay (DelayBlock) */
    if (state->iteration == 0) {
        state->signals[2][state->current_idx] = state->signals[5][state->current_idx];
    } else {
        state->signals[2][state->current_idx] = state->signals[1][(state->current_idx + HISTORY_SIZE - 1) % HISTORY_SIZE];
    }
    /* Block: Adder (AdderBlock) */
    state->signals[1][state->current_idx] =state->signals[2][state->current_idx] + state->signals[0][state->current_idx];

    /* Update iteration */
    state->iteration++;
}

/* Main simulation function */
int main(int argc, char* argv[]) {
    /* Parse command line arguments */
    int num_iterations = MAX_ITERATIONS;
    double delta_t = DEFAULT_DELTA_T;
    FILE* trace_file = NULL;

    if (argc > 1) num_iterations = atoi(argv[1]);
    if (argc > 2) delta_t = atof(argv[2]);
    if (argc > 3) {
        trace_file = fopen(argv[3], "w");
        if (!trace_file) {
            fprintf(stderr, "Error: Cannot open trace file '%s'\n", argv[3]);
            return 1;
        }
    } else {
        trace_file = stdout;
    }

    /* Initialize CBD state */
    CBDState state;
    cbd_init(&state, delta_t);

    /* Write CSV header */
    fprintf(trace_file, "iteration,time,Const2_OUT1,Adder_OUT1,Delay_OUT1,AdditionCBD.Const1_OUT1,AdditionCBD.Const2_OUT1,AdditionCBD.Adder_OUT1\n");

    /* Simulation loop */
    for (int iter = 0; iter < num_iterations; iter++) {
        /* Execute one step */
        cbd_step(&state);

        /* Write trace data */
        fprintf(trace_file, "%d,%f", state.iteration, state.time);
        fprintf(trace_file, ",%f", state.signals[0][state.current_idx]);
        fprintf(trace_file, ",%f", state.signals[1][state.current_idx]);
        fprintf(trace_file, ",%f", state.signals[2][state.current_idx]);
        fprintf(trace_file, ",%f", state.signals[3][state.current_idx]);
        fprintf(trace_file, ",%f", state.signals[4][state.current_idx]);
        fprintf(trace_file, ",%f", state.signals[5][state.current_idx]);
        fprintf(trace_file, "\n");

        /* Advance time and ring buffer */
        state.time += state.delta_t;
        state.current_idx = (state.current_idx + 1) % HISTORY_SIZE;
    }

    /* Cleanup */
    if (trace_file != stdout) {
        fclose(trace_file);
    }

    printf("Simulation complete: %d iterations\n", num_iterations);
    return 0;
}