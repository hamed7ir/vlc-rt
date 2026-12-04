/* vlc-rt: <sys/stat.h> = the UCRT's plus the POSIX mode names mingw-w64 has (S_IS*(), S_I*USR ...).
 * written with the underscore names, which the UCRT always defines (the plain ones need the non-std names on).
 */
#ifndef VLCRT_SYS_STAT_H
#define VLCRT_SYS_STAT_H

#include <sys/types.h>
#include_next <sys/stat.h>

#ifndef S_IFMT
#define S_IFMT   _S_IFMT
#define S_IFDIR  _S_IFDIR
#define S_IFCHR  _S_IFCHR
#define S_IFREG  _S_IFREG
#endif
#ifndef S_IFIFO
#define S_IFIFO  _S_IFIFO
#endif
#ifndef S_IFBLK
#define S_IFBLK  0x3000
#endif

#ifndef S_IRUSR
#define S_IRUSR  _S_IREAD
#define S_IWUSR  _S_IWRITE
#define S_IXUSR  _S_IEXEC
#endif
#ifndef S_IRWXU
#define S_IRWXU  (S_IRUSR | S_IWUSR | S_IXUSR)
#endif
#ifndef S_IRGRP
#define S_IRGRP  (S_IRUSR >> 3)
#define S_IWGRP  (S_IWUSR >> 3)
#define S_IXGRP  (S_IXUSR >> 3)
#define S_IRWXG  (S_IRWXU >> 3)
#define S_IROTH  (S_IRGRP >> 3)
#define S_IWOTH  (S_IWGRP >> 3)
#define S_IXOTH  (S_IXGRP >> 3)
#define S_IRWXO  (S_IRWXG >> 3)
#endif

#ifndef S_ISDIR
#define S_ISDIR(m)  (((m) & _S_IFMT) == _S_IFDIR)
#endif
#ifndef S_ISREG
#define S_ISREG(m)  (((m) & _S_IFMT) == _S_IFREG)
#endif
#ifndef S_ISCHR
#define S_ISCHR(m)  (((m) & _S_IFMT) == _S_IFCHR)
#endif
#ifndef S_ISFIFO
#define S_ISFIFO(m) (((m) & _S_IFMT) == _S_IFIFO)
#endif
#ifndef S_ISBLK
#define S_ISBLK(m)  (((m) & _S_IFMT) == 0x3000)
#endif

#endif /* VLCRT_SYS_STAT_H */
