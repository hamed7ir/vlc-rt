/* vlc-rt: runs while libvlc.dll's static CRT starts (a .CRT$XCU initializer; the object is named on the link line,
 * and a non-COMDAT section is never dropped by /OPT:REF).
 *
 * VLC 3 is written for mingw-w64 on the system msvcrt.dll, where a CRT call with a bad argument (close(-1),
 * setvbuf size 0, a bad fd ...) just fails with EINVAL. The UCRT's default invalid-parameter handler ends the
 * process instead (0xC0000409). A handler that returns gives VLC the behaviour it expects: the call fails with
 * EINVAL and VLC handles the error. Only libvlc.dll's CRT: all VLC code runs there.
 */
#include <stdlib.h>
#include <wchar.h>

static void __cdecl vlcrt_invalid_parameter(const wchar_t *expr, const wchar_t *func, const wchar_t *file,
                                            unsigned int line, uintptr_t reserved)
{
    (void)expr; (void)func; (void)file; (void)line; (void)reserved;
}

static int __cdecl vlcrt_init(void)
{
    _set_invalid_parameter_handler(vlcrt_invalid_parameter);
    return 0;
}

/* C initializers (.CRT$XIU) run before C++ ones and before DllMain; int-returning, 0 = ok */
#pragma section(".CRT$XIU", long, read)
__declspec(allocate(".CRT$XIU")) int (__cdecl *vlcrt_init_ptr)(void) = vlcrt_init;
