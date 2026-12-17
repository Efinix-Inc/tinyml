/* Minimal C library hooks for QEMU 'virt' (qemu-system-riscv32 -M virt -bios none):
 * stdout -> NS16550 UART at 0x10000000, exit -> sifive_test device (0x5555 = pass).
 * Works with newlib (Efinix RISC-V IDE GCC) and picolibc. */
#include <stddef.h>
#include <stdio.h>
#define UART0 ((volatile unsigned char *)0x10000000)
#define TEST  ((volatile unsigned int *)0x00100000)

void _exit(int code) { *TEST = code ? ((unsigned)code << 16) | 0x3333 : 0x5555; for (;;) ; }

#ifdef __PICOLIBC__
static int uart_putc(char c, FILE *f) { (void)f; *UART0 = (unsigned char)c; return (unsigned char)c; }
static FILE uart_file = FDEV_SETUP_STREAM(uart_putc, NULL, NULL, _FDEV_SETUP_WRITE);
FILE *const stdout = &uart_file;
FILE *const stderr = &uart_file;
void exit(int code) { fflush(stdout); _exit(code); }
#else
#include <sys/types.h>
int _write(int fd, const char *b, int n) { (void)fd; for (int i = 0; i < n; i++) *UART0 = b[i]; return n; }
extern char __heap_start[];
void *_sbrk(ptrdiff_t inc) { static char *brk = __heap_start; char *p = brk; brk += inc; return p; }
int _close(int f) { (void)f; return -1; }
int _fstat(int f, void *s) { (void)f; (void)s; return 0; }
int _isatty(int f) { (void)f; return 1; }
int _lseek(int f, int o, int w) { (void)f; (void)o; (void)w; return 0; }
int _read(int f, char *b, int n) { (void)f; (void)b; (void)n; return 0; }
int _kill(int p, int s) { (void)p; (void)s; return -1; }
int _getpid(void) { return 1; }
#endif
