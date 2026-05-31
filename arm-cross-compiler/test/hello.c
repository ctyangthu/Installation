#include <stdio.h>
#include <stdint.h>

int main(void) {
    printf("Hello from ARM!\n");
    printf("sizeof(int)    = %zu bytes\n", sizeof(int));
    printf("sizeof(long)   = %zu bytes\n", sizeof(long));
    printf("sizeof(void*)  = %zu bytes\n", sizeof(void *));
    return 0;
}
