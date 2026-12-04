/* vlc-rt: <sys/time.h> for MSVC (mingw-w64 has one): <time.h>, struct timeval from winsock2.h (where the SDK
 * defines it; a second definition here would clash with it), and gettimeofday the way mingw's libmingwex has it,
 * as an inline under its own name (12-01: libdvdread, libdvdnav). VLC's own code includes winsock2.h on _WIN32
 * and builds its compat gettimeofday.c; the object-like macro renames a declaration too, so the two never meet.
 */
#ifndef VLCRT_SYS_TIME_H
#define VLCRT_SYS_TIME_H

#include <time.h>
#ifndef _WINSOCKAPI_   /* winsock.h (full windows.h) or winsock2.h already in: timeval is there */
#include <winsock2.h>
#endif

struct timezone;

static __inline int vlcrt_gettimeofday(struct timeval *tv, struct timezone *tz)
{
    FILETIME ft;
    unsigned __int64 t;
    (void)tz;
    GetSystemTimeAsFileTime(&ft);
    t = ((unsigned __int64)ft.dwHighDateTime << 32) | ft.dwLowDateTime;
    t -= 116444736000000000ULL; /* 1601-01-01 -> 1970-01-01 in 100 ns units */
    tv->tv_sec = (long)(t / 10000000);
    tv->tv_usec = (long)((t % 10000000) / 10);
    return 0;
}
#define gettimeofday vlcrt_gettimeofday

#endif /* VLCRT_SYS_TIME_H */
