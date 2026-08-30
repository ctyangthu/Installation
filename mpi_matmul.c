/*
 * MPI Parallel Matrix Multiplication: C = A * B
 *
 * Strategy: scatter rows of A to all processes, broadcast B,
 * each process computes its chunk of C, then gather back to root.
 *
 * Compile: mpicc -O2 -o mpi_matmul mpi_matmul.c
 * Run:     mpirun -np 4 ./mpi_matmul [N]   (default N=1024)
 */

#include <mpi.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static void fill_matrix(double *M, int rows, int cols)
{
    for (int i = 0; i < rows * cols; i++)
        M[i] = (double)rand() / RAND_MAX;
}

/* Reference serial multiplication (root only, for correctness check) */
static void serial_matmul(const double *A, const double *B, double *C,
                           int N)
{
    for (int i = 0; i < N; i++)
        for (int k = 0; k < N; k++) {
            double aik = A[i * N + k];
            for (int j = 0; j < N; j++)
                C[i * N + j] += aik * B[k * N + j];
        }
}

static double max_abs_diff(const double *X, const double *Y, int n)
{
    double d = 0.0;
    for (int i = 0; i < n; i++) {
        double diff = X[i] - Y[i];
        if (diff < 0) diff = -diff;
        if (diff > d) d = diff;
    }
    return d;
}

int main(int argc, char *argv[])
{
    MPI_Init(&argc, &argv);

    int rank, nprocs;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &nprocs);

    int N = (argc > 1) ? atoi(argv[1]) : 1024;

    if (N <= 0 || N % nprocs != 0) {
        if (rank == 0)
            fprintf(stderr, "N (%d) must be positive and divisible by nprocs (%d)\n",
                    N, nprocs);
        MPI_Finalize();
        return 1;
    }

    int rows_per_proc = N / nprocs;   /* rows of A each process owns */

    /* ------------------------------------------------------------------ */
    /* Allocate matrices                                                    */
    /* ------------------------------------------------------------------ */
    double *A      = NULL;   /* full A  – only on root          */
    double *C      = NULL;   /* full C  – only on root          */
    double *C_ref  = NULL;   /* serial reference – only on root */
    double *B      = (double *)calloc((size_t)N * N, sizeof(double));
    double *A_local = (double *)calloc((size_t)rows_per_proc * N, sizeof(double));
    double *C_local = (double *)calloc((size_t)rows_per_proc * N, sizeof(double));

    if (!B || !A_local || !C_local) {
        fprintf(stderr, "rank %d: allocation failed\n", rank);
        MPI_Abort(MPI_COMM_WORLD, 1);
    }

    if (rank == 0) {
        A     = (double *)malloc((size_t)N * N * sizeof(double));
        C     = (double *)calloc((size_t)N * N, sizeof(double));
        C_ref = (double *)calloc((size_t)N * N, sizeof(double));
        if (!A || !C || !C_ref) {
            fprintf(stderr, "root: allocation failed\n");
            MPI_Abort(MPI_COMM_WORLD, 1);
        }
        srand((unsigned)time(NULL));
        fill_matrix(A, N, N);
        fill_matrix(B, N, N);
    }

    /* ------------------------------------------------------------------ */
    /* Distribute data                                                      */
    /* ------------------------------------------------------------------ */
    double t_start = MPI_Wtime();

    /* Send rows_per_proc rows of A to each process */
    MPI_Scatter(A, rows_per_proc * N, MPI_DOUBLE,
                A_local, rows_per_proc * N, MPI_DOUBLE,
                0, MPI_COMM_WORLD);

    /* Every process needs all of B */
    MPI_Bcast(B, N * N, MPI_DOUBLE, 0, MPI_COMM_WORLD);

    /* ------------------------------------------------------------------ */
    /* Local multiplication: A_local (rows_per_proc × N) * B (N × N)      */
    /* ------------------------------------------------------------------ */
    for (int i = 0; i < rows_per_proc; i++)
        for (int k = 0; k < N; k++) {
            double aik = A_local[i * N + k];
            if (aik == 0.0) continue;
            for (int j = 0; j < N; j++)
                C_local[i * N + j] += aik * B[k * N + j];
        }

    /* ------------------------------------------------------------------ */
    /* Collect results                                                      */
    /* ------------------------------------------------------------------ */
    MPI_Gather(C_local, rows_per_proc * N, MPI_DOUBLE,
               C,       rows_per_proc * N, MPI_DOUBLE,
               0, MPI_COMM_WORLD);

    double t_end = MPI_Wtime();

    /* ------------------------------------------------------------------ */
    /* Root: verify and report                                              */
    /* ------------------------------------------------------------------ */
    if (rank == 0) {
        printf("Matrix size  : %d x %d\n", N, N);
        printf("MPI processes: %d\n", nprocs);
        printf("Parallel time: %.4f s\n", t_end - t_start);

        /* Correctness check (only practical for small N) */
        if (N <= 512) {
            double t0 = MPI_Wtime();
            serial_matmul(A, B, C_ref, N);
            double t1 = MPI_Wtime();
            printf("Serial time  : %.4f s\n", t1 - t0);

            double err = max_abs_diff(C, C_ref, N * N);
            printf("Max |error|  : %e  %s\n", err,
                   err < 1e-9 ? "[PASS]" : "[FAIL]");
        }

        double gflops = 2.0 * N * N * N / (t_end - t_start) / 1e9;
        printf("Performance  : %.2f GFLOP/s\n", gflops);

        free(A);
        free(C);
        free(C_ref);
    }

    free(B);
    free(A_local);
    free(C_local);

    MPI_Finalize();
    return 0;
}
