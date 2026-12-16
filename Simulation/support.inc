// Formats with printed support powers. Mode zero keeps the full collection rules.
#ifdef SUPPORT_TEST
int iriMode=0,yarrowMode=0;
#else
// Bit 1 gives two-hex reach, 2 enables self-targeting and 4 restricts Iri to seals.
constexpr int iriMode=7,yarrowMode=3;
#endif
