/* vlc-rt: a small <unistd.h> for the MSVC C runtime: the POSIX names VLC and its libraries use, mapped to the
 * UCRT's (<io.h>, <process.h>, <direct.h>). Needs _CRT_DECLARE_NONSTDC_NAMES=1 (see vlc-msvc.h) for read/write/
 * close/... without the underscore. 64-bit file offsets: off_t is long long (vlc-msvc.h), lseek -> _lseeki64.
 */
#ifndef VLCRT_UNISTD_H
#define VLCRT_UNISTD_H

#include <sys/types.h>   /* ssize_t, pid_t (compat wrapper) */
#include <io.h>
#include <process.h>
#include <direct.h>
#include <stdint.h>
#include <stdlib.h>

#ifdef __cplusplus
extern "C" {
#endif

#ifndef R_OK
#define F_OK 0
#define W_OK 2
#define R_OK 4
#define X_OK 0   /* the UCRT's access() rejects 1 */
#endif

#ifndef STDIN_FILENO
#define STDIN_FILENO  0
#define STDOUT_FILENO 1
#define STDERR_FILENO 2
#endif

#ifndef lseek
#define lseek _lseeki64
#endif

static __inline int fsync(int fd) { return _commit(fd); }
static __inline int ftruncate(int fd, long long size) { return _chsize_s(fd, size) == 0 ? 0 : -1; }

#ifdef __cplusplus
}
#endif

#endif /* VLCRT_UNISTD_H */
