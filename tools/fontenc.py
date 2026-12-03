def enc_glyph(g):
    out=bytearray(0x38)
    for h in range(2):
        for y in range(14):
            a=b=0
            for x in range(8):
                v=int(g[y][h*8+x])
                a|=(v&1)<<(7-x); b|=((v>>1)&1)<<(7-x)
            out[h*28+y*2]=a; out[h*28+y*2+1]=b
    return bytes(out)
