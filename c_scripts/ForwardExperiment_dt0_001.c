/* 
 * Generated C code for CBD model: ForwardExperiment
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
#include <time.h>

/* Configuration */
#define MAX_ITERATIONS 1000
#define HISTORY_SIZE 2
#define NUM_SIGNALS 21

/* Signal Name Macros */
#define Clock_adder_OUT1 10
#define Clock_const1_OUT1 9
#define Clock_const2_OUT1 11
#define Clock_delay_OUT1 12
#define ForwardsEuler_delay_value_OUT1 15
#define ForwardsEuler_delta_t_OUT1 13
#define ForwardsEuler_oKnOVIbmtpoETuER0DH0_12_OUT1 20
#define ForwardsEuler_one_OUT1 19
#define ForwardsEuler_product_OUT1 14
#define ForwardsEuler_sum_OUT1 16
#define ForwardsEuler_zero_OUT1 18
#define ForwardsEuler_zero_one_flipflop_OUT1 17
#define g_z7u9qRjq9IIa_rlDleww_10_OUT1 3
#define g_z7u9qRjq9IIa_rlDleww_14_OUT1 4
#define g_z7u9qRjq9IIa_rlDleww_18_OUT1 5
#define g_z7u9qRjq9IIa_rlDleww_25_OUT1 6
#define g_z7u9qRjq9IIa_rlDleww_28_OUT1 7
#define g_z7u9qRjq9IIa_rlDleww_33_OUT1 8
#define g_z7u9qRjq9IIa_rlDleww_6_OUT1 1
#define g_z7u9qRjq9IIa_rlDleww_8_OUT1 2
#define zero_OUT1 0

/* Signal Access Macros */
#define GET(sig) (state->signals[sig][state->current_idx])
#define GET_NOPTR(sig) (state.signals[sig][state.current_idx])
#define GET_PREV(sig) (state->signals[sig][(state->current_idx + HISTORY_SIZE - 1) % HISTORY_SIZE])
#define SET(sig, val) (state->signals[sig][state->current_idx] = (val))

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
    /* Block: ForwardsEuler.delta_t (ConstantBlock) */
    SET(ForwardsEuler_delta_t_OUT1, 0.001);
    /* Block: Clock.const1 (ConstantBlock) */
    SET(Clock_const1_OUT1, 0.001);
    /* Block: g.z7u9qRjq9IIa_rlDleww-8 (ConstantBlock) */
    SET(g_z7u9qRjq9IIa_rlDleww_8_OUT1, 3);
    /* Block: Clock.const2 (ConstantBlock) */
    SET(Clock_const2_OUT1, 0);
    /* Block: g.z7u9qRjq9IIa_rlDleww-25 (ConstantBlock) */
    SET(g_z7u9qRjq9IIa_rlDleww_25_OUT1, 2);
    /* Block: zero (ConstantBlock) */
    SET(zero_OUT1, 0);
    /* Block: g.z7u9qRjq9IIa_rlDleww-6 (ConstantBlock) */
    SET(g_z7u9qRjq9IIa_rlDleww_6_OUT1, 2);
    /* Block: ForwardsEuler.zero (ConstantBlock) */
    SET(ForwardsEuler_zero_OUT1, 0);
    /* Block: Clock.delay (DelayBlock) */
    if (state->iteration == 0) {
        SET(Clock_delay_OUT1, GET(Clock_const2_OUT1));
    } else {
        SET(Clock_delay_OUT1, GET_PREV(Clock_adder_OUT1));
    }
    /* Block: ForwardsEuler.delay_value (DelayBlock) */
    if (state->iteration == 0) {
        SET(ForwardsEuler_delay_value_OUT1, GET(zero_OUT1));
    } else {
        SET(ForwardsEuler_delay_value_OUT1, GET_PREV(ForwardsEuler_sum_OUT1));
    }
    /* Block: ForwardsEuler.zero_one_flipflop (DelayBlock) */
    if (state->iteration == 0) {
        SET(ForwardsEuler_zero_one_flipflop_OUT1, GET(ForwardsEuler_zero_OUT1));
    } else {
        SET(ForwardsEuler_zero_one_flipflop_OUT1, GET_PREV(ForwardsEuler_one_OUT1));
    }
    /* Block: g.z7u9qRjq9IIa_rlDleww-18 (AdderBlock) */
    SET(g_z7u9qRjq9IIa_rlDleww_18_OUT1,GET(Clock_delay_OUT1) + GET(g_z7u9qRjq9IIa_rlDleww_8_OUT1));
    /* Block: g.z7u9qRjq9IIa_rlDleww-33 (AdderBlock) */
    SET(g_z7u9qRjq9IIa_rlDleww_33_OUT1,GET(g_z7u9qRjq9IIa_rlDleww_6_OUT1) + GET(Clock_delay_OUT1));
    /* Block: Clock.adder (AdderBlock) */
    SET(Clock_adder_OUT1,GET(Clock_const1_OUT1) + GET(Clock_delay_OUT1));
    /* Block: g.z7u9qRjq9IIa_rlDleww-10 (PowerBlock) */
    SET(g_z7u9qRjq9IIa_rlDleww_10_OUT1, pow(GET(g_z7u9qRjq9IIa_rlDleww_18_OUT1), GET(g_z7u9qRjq9IIa_rlDleww_25_OUT1)) );
    /* Block: g.z7u9qRjq9IIa_rlDleww-14 (InverterBlock) */
    if (fabs(GET(g_z7u9qRjq9IIa_rlDleww_10_OUT1)) < 1e-30) {
    fprintf(stderr, "Error: Division by zero in InverterBlock ID g.z7u9qRjq9IIa_rlDleww-14\n");
    exit(1);
}
SET(g_z7u9qRjq9IIa_rlDleww_14_OUT1, 1/GET(g_z7u9qRjq9IIa_rlDleww_10_OUT1));
    /* Block: g.z7u9qRjq9IIa_rlDleww-28 (ProductBlock) */
    SET(g_z7u9qRjq9IIa_rlDleww_28_OUT1,GET(g_z7u9qRjq9IIa_rlDleww_33_OUT1) * GET(g_z7u9qRjq9IIa_rlDleww_14_OUT1));
    /* Block: ForwardsEuler.product (ProductBlock) */
    SET(ForwardsEuler_product_OUT1,GET(ForwardsEuler_delta_t_OUT1) * GET(g_z7u9qRjq9IIa_rlDleww_28_OUT1));
    /* Block: ForwardsEuler.oKnOVIbmtpoETuER0DH0-12 (ProductBlock) */
    SET(ForwardsEuler_oKnOVIbmtpoETuER0DH0_12_OUT1,GET(ForwardsEuler_zero_one_flipflop_OUT1) * GET(ForwardsEuler_product_OUT1));
    /* Block: ForwardsEuler.sum (AdderBlock) */
    SET(ForwardsEuler_sum_OUT1,GET(ForwardsEuler_oKnOVIbmtpoETuER0DH0_12_OUT1) + GET(ForwardsEuler_delay_value_OUT1));

    /* Update iteration */
    state->iteration++;
}
/* Execute one simulation step */
void cbd_step(CBDState* state) {
    /* Compute blocks in dependency order */
    /* Block: ForwardsEuler.delta_t (ConstantBlock) */
    SET(ForwardsEuler_delta_t_OUT1, 0.001);
    /* Block: g.z7u9qRjq9IIa_rlDleww-8 (ConstantBlock) */
    SET(g_z7u9qRjq9IIa_rlDleww_8_OUT1, 3);
    /* Block: ForwardsEuler.delay_value (DelayBlock) */
    if (state->iteration == 0) {
        SET(ForwardsEuler_delay_value_OUT1, GET(zero_OUT1));
    } else {
        SET(ForwardsEuler_delay_value_OUT1, GET_PREV(ForwardsEuler_sum_OUT1));
    }
    /* Block: Clock.delay (DelayBlock) */
    if (state->iteration == 0) {
        SET(Clock_delay_OUT1, GET(Clock_const2_OUT1));
    } else {
        SET(Clock_delay_OUT1, GET_PREV(Clock_adder_OUT1));
    }
    /* Block: ForwardsEuler.one (ConstantBlock) */
    SET(ForwardsEuler_one_OUT1, 1);
    /* Block: Clock.const1 (ConstantBlock) */
    SET(Clock_const1_OUT1, 0.001);
    /* Block: g.z7u9qRjq9IIa_rlDleww-25 (ConstantBlock) */
    SET(g_z7u9qRjq9IIa_rlDleww_25_OUT1, 2);
    /* Block: g.z7u9qRjq9IIa_rlDleww-6 (ConstantBlock) */
    SET(g_z7u9qRjq9IIa_rlDleww_6_OUT1, 2);
    /* Block: g.z7u9qRjq9IIa_rlDleww-18 (AdderBlock) */
    SET(g_z7u9qRjq9IIa_rlDleww_18_OUT1,GET(Clock_delay_OUT1) + GET(g_z7u9qRjq9IIa_rlDleww_8_OUT1));
    /* Block: ForwardsEuler.zero_one_flipflop (DelayBlock) */
    if (state->iteration == 0) {
        SET(ForwardsEuler_zero_one_flipflop_OUT1, GET(ForwardsEuler_zero_OUT1));
    } else {
        SET(ForwardsEuler_zero_one_flipflop_OUT1, GET_PREV(ForwardsEuler_one_OUT1));
    }
    /* Block: Clock.adder (AdderBlock) */
    SET(Clock_adder_OUT1,GET(Clock_const1_OUT1) + GET(Clock_delay_OUT1));
    /* Block: g.z7u9qRjq9IIa_rlDleww-33 (AdderBlock) */
    SET(g_z7u9qRjq9IIa_rlDleww_33_OUT1,GET(g_z7u9qRjq9IIa_rlDleww_6_OUT1) + GET(Clock_delay_OUT1));
    /* Block: g.z7u9qRjq9IIa_rlDleww-10 (PowerBlock) */
    SET(g_z7u9qRjq9IIa_rlDleww_10_OUT1, pow(GET(g_z7u9qRjq9IIa_rlDleww_18_OUT1), GET(g_z7u9qRjq9IIa_rlDleww_25_OUT1)) );
    /* Block: g.z7u9qRjq9IIa_rlDleww-14 (InverterBlock) */
    if (fabs(GET(g_z7u9qRjq9IIa_rlDleww_10_OUT1)) < 1e-30) {
    fprintf(stderr, "Error: Division by zero in InverterBlock ID g.z7u9qRjq9IIa_rlDleww-14\n");
    exit(1);
}
SET(g_z7u9qRjq9IIa_rlDleww_14_OUT1, 1/GET(g_z7u9qRjq9IIa_rlDleww_10_OUT1));
    /* Block: g.z7u9qRjq9IIa_rlDleww-28 (ProductBlock) */
    SET(g_z7u9qRjq9IIa_rlDleww_28_OUT1,GET(g_z7u9qRjq9IIa_rlDleww_33_OUT1) * GET(g_z7u9qRjq9IIa_rlDleww_14_OUT1));
    /* Block: ForwardsEuler.product (ProductBlock) */
    SET(ForwardsEuler_product_OUT1,GET(ForwardsEuler_delta_t_OUT1) * GET(g_z7u9qRjq9IIa_rlDleww_28_OUT1));
    /* Block: ForwardsEuler.oKnOVIbmtpoETuER0DH0-12 (ProductBlock) */
    SET(ForwardsEuler_oKnOVIbmtpoETuER0DH0_12_OUT1,GET(ForwardsEuler_zero_one_flipflop_OUT1) * GET(ForwardsEuler_product_OUT1));
    /* Block: ForwardsEuler.sum (AdderBlock) */
    SET(ForwardsEuler_sum_OUT1,GET(ForwardsEuler_oKnOVIbmtpoETuER0DH0_12_OUT1) + GET(ForwardsEuler_delay_value_OUT1));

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
    fprintf(trace_file, "iteration,Clock.adder_OUT1,Clock.const1_OUT1,Clock.const2_OUT1,Clock.delay_OUT1,ForwardsEuler.delay_value_OUT1,ForwardsEuler.delta_t_OUT1,ForwardsEuler.oKnOVIbmtpoETuER0DH0-12_OUT1,ForwardsEuler.one_OUT1,ForwardsEuler.product_OUT1,ForwardsEuler.sum_OUT1,ForwardsEuler.zero_OUT1,ForwardsEuler.zero_one_flipflop_OUT1,g.z7u9qRjq9IIa_rlDleww-10_OUT1,g.z7u9qRjq9IIa_rlDleww-14_OUT1,g.z7u9qRjq9IIa_rlDleww-18_OUT1,g.z7u9qRjq9IIa_rlDleww-25_OUT1,g.z7u9qRjq9IIa_rlDleww-28_OUT1,g.z7u9qRjq9IIa_rlDleww-33_OUT1,g.z7u9qRjq9IIa_rlDleww-6_OUT1,g.z7u9qRjq9IIa_rlDleww-8_OUT1,zero_OUT1,benchmark_clock\n");

    /* Benchmarking variables */
    clock_t start_t, end_t;
    double total_t;

    /* Start clock */
    start_t = clock();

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
        fprintf(trace_file, ",%f", GET_NOPTR(Clock_adder_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(Clock_const1_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(Clock_const2_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(Clock_delay_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(ForwardsEuler_delay_value_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(ForwardsEuler_delta_t_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(ForwardsEuler_oKnOVIbmtpoETuER0DH0_12_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(ForwardsEuler_one_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(ForwardsEuler_product_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(ForwardsEuler_sum_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(ForwardsEuler_zero_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(ForwardsEuler_zero_one_flipflop_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(g_z7u9qRjq9IIa_rlDleww_10_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(g_z7u9qRjq9IIa_rlDleww_14_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(g_z7u9qRjq9IIa_rlDleww_18_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(g_z7u9qRjq9IIa_rlDleww_25_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(g_z7u9qRjq9IIa_rlDleww_28_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(g_z7u9qRjq9IIa_rlDleww_33_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(g_z7u9qRjq9IIa_rlDleww_6_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(g_z7u9qRjq9IIa_rlDleww_8_OUT1));
        fprintf(trace_file, ",%f", GET_NOPTR(zero_OUT1));
        total_t = (double)(clock() - start_t) / CLOCKS_PER_SEC;
        fprintf(trace_file, ",%f", total_t);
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