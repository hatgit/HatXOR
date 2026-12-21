"""Check Paper I section 6's proposed predicate independently of any proof engine."""
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
B = 1 << 128
U, L = divmod(N - 1, B)

def accepts(v, slack, carry, inverse):
    if not (0 <= v < B*B and 0 <= slack < B*B and carry in (0, 1)):
        return False
    hi, lo = divmod(v, B)
    dh, dl = divmod(slack, B)
    return ((lo + dl - L - B*carry) % N == 0 and
            (hi + dh + carry - U) % N == 0 and
            (v.bit_count()*inverse) % N == 1)

def main():
    cases = {0, 1, L, L+1, B-1, B, B+1, B*B-1, N-2, N-1, N, N+1}
    cases.update(1 << i for i in range(256))
    for v in cases:
        slack = (N-1-v) % (B*B)
        carry = int(v%B + slack%B >= B)
        inverse = pow(v.bit_count(), -1, N) if v else 0
        if accepts(v, slack, carry, inverse) != (1 <= v < N):
            raise ValueError('Wrong range verdict')
        for args in [(slack,1-carry,inverse),(slack,2,inverse),
                     (slack^1,carry,inverse),(slack^B,carry,inverse),(slack,carry,0)]:
            if accepts(v,*args):
                raise ValueError('Inconsistent witness accepted')
    k, x = 1 << 255, (1 << 255)-1
    if not (0 < k < N and 0 < x < N and (k ^ x) >= N):
        raise ValueError('Third range check')
    print('PASS',len(cases),'range inputs, altered witnesses and distinct XOR output check')

if __name__=='__main__':
    main()
