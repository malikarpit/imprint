#include <stddef.h>
#include <stdint.h>

/* Simple FNV-1a 32-bit checksum for demonstration. */
uint32_t fnv1a_32(const uint8_t *data, size_t len) {
    uint32_t hash = 2166136261u;
    for (size_t i = 0; i < len; ++i) {
        hash ^= data[i];
        hash *= 16777619u;
    }
    return hash;
}
