/* The caller's socket: send every screen update at once. In its own file
 * because the Windows socket headers and OpenDoor.h don't mix. The reason
 * is in door_init.c. */
#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#else
#include <sys/types.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#endif
#include "../include/anetdraw.h"

void ad_socket_nodelay(long handle)
{
    int on = 1;
#ifdef _WIN32
    setsockopt((SOCKET)handle, IPPROTO_TCP, TCP_NODELAY, (const char *)&on, sizeof on);
#else
    setsockopt((int)handle, IPPROTO_TCP, TCP_NODELAY, &on, sizeof on);
#endif
}
