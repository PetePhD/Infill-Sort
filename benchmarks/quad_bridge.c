#include <stdint.h>
#include "vendor/quadsort/quadsort.h"

// Instantiate the upstream macro comparator on the shared two-word record ABI.
// The same hot comparison reads only the signed key in all comparison sorts.
struct Record { int32_t key; uint32_t id; };
_Static_assert(sizeof(struct Record) == 8, "unexpected record layout");
#define VAR struct Record
#define FUNC(NAME) tagged_##NAME
#define cmp(a,b) ((a)->key > (b)->key)
#include "vendor/quadsort/quadsort.c"
#undef cmp
#undef FUNC
#undef VAR

void quad_records(void* records, size_t n) { tagged_quadsort(records, n, NULL); }
