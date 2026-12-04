/* vlc-rt: <sys/types.h> = the UCRT's plus the mingw-w64 types it lacks (ssize_t, mode_t, pid_t).
 * ssize_t matches the SDK's SSIZE_T (basetsd.h), which libvlc_media.h typedefs ssize_t to under _MSC_VER.
 */
#ifndef VLCRT_SYS_TYPES_H
#define VLCRT_SYS_TYPES_H

#include_next <sys/types.h>

#ifndef _SSIZE_T_DEFINED
#define _SSIZE_T_DEFINED
#ifdef _WIN64
typedef __int64 ssize_t;
#else
typedef long ssize_t;
#endif
#endif
#ifndef SSIZE_MAX
#ifdef _WIN64
#define SSIZE_MAX 9223372036854775807i64
#else
#define SSIZE_MAX 2147483647L
#endif
#endif

#ifndef _MODE_T_
#define _MODE_T_
typedef unsigned short mode_t;
#endif

#ifndef _PID_T_
#define _PID_T_
/* mingw-w64's width: __int64 on 64-bit windows (winpthreads checks it) */
#ifdef _WIN64
typedef __int64 pid_t;
#else
typedef int pid_t;
#endif
#endif

#endif /* VLCRT_SYS_TYPES_H */
