/* vlc-rt: included first in every C/C++ file of the VLC build (-include, scripts/vlc-configure.sh).
 * Fills the gaps between mingw-w64 (what VLC 3 expects on Windows) and the MSVC C runtime (what we link).
 */
#ifndef VLCRT_MSVC_H
#define VLCRT_MSVC_H

/* not for assembler sources: -include reaches the arm_neon .S files too */
#if defined(_MSC_VER) && !defined(__MINGW32__) && !defined(__ASSEMBLER__)

/* the POSIX names (read, write, close, open, fileno, strdup ...) without the underscore; clang defines __STDC__,
 * which hides them otherwise */
#ifndef _CRT_DECLARE_NONSTDC_NAMES
#define _CRT_DECLARE_NONSTDC_NAMES 1
#endif
#ifndef _CRT_SECURE_NO_WARNINGS
#define _CRT_SECURE_NO_WARNINGS 1
#endif
#ifndef _CRT_NONSTDC_NO_WARNINGS
#define _CRT_NONSTDC_NO_WARNINGS 1
#endif

/* M_PI, M_PI_2 ... from math.h, as mingw-w64 has them by default */
#ifndef _USE_MATH_DEFINES
#define _USE_MATH_DEFINES 1
#endif

/* windows.h min()/max() break std::numeric_limits<T>::max() and friends in the C++ modules */
#if defined(__cplusplus) && !defined(NOMINMAX)
#define NOMINMAX 1
#endif

/* 64-bit off_t like mingw-w64 with _FILE_OFFSET_BITS=64 (large files); _off_t stays long so the CRT's own
 * struct _stat keeps its layout. must come before the CRT's sys/types.h. */
#ifndef _OFF_T_DEFINED
#define _OFF_T_DEFINED
typedef long _off_t;
typedef long long off_t;
#endif

/* ssize_t, mode_t, pid_t (compat sys/types.h). only types here: a function declared in every file would break
 * configure's link tests (char strdup(); ...) and its undeclared-builtin probe. S_IS*() and S_I*USR come with
 * compat <sys/stat.h>, strcasecmp/strncasecmp with compat <string.h>. */
#include <stdint.h>
#include <sys/types.h>

/* shutdown() how values: POSIX names for SD_RECEIVE/SD_SEND/SD_BOTH */
#ifndef SHUT_RD
#define SHUT_RD   0
#define SHUT_WR   1
#define SHUT_RDWR 2
#endif

#endif /* _MSC_VER && !__MINGW32__ */
#endif /* VLCRT_MSVC_H */
