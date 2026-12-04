/* vlc-rt: only <dirent.h> for gnulib packages (gnutls's x509/verify-high2.c), which build without the compat
 * layer (scripts/vlc-contrib.sh, -idirafter: searched after the system headers). the real one: ../include/dirent.h
 */
#include "../include/dirent.h"
