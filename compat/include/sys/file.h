/* vlc-rt: <sys/file.h> for MSVC (mingw-w64 has one, with nothing Windows code needs beyond these includes).
 * libgpg-error's estream.c includes it unconditionally (12-02).
 */
#ifndef VLCRT_SYS_FILE_H
#define VLCRT_SYS_FILE_H

#include <sys/types.h>
#include <fcntl.h>
#include <io.h>

#endif /* VLCRT_SYS_FILE_H */
