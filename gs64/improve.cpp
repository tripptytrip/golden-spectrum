// Optional GS64 witness search. The Python proof checks only the resulting
// integers. Add one fixed row and subtract another (with a zero row available).
// These moves leave the determinant sum unchanged.
#include <algorithm>
#include <bit>
#include <cassert>
#include <climits>
#include <cstdint>
#include <iostream>
#include <random>
#include <string>
using namespace std;
constexpr int n = 397;
using Mask = uint64_t;
int B[n][n], I[4], T[4], d[n], H[n][n], which[n], cur[n];
static mt19937 rng;
void emit() {
  for (int x : cur)
    cout << "0123456789abcdef"[x];
  cout << endl;
}
inline int cost(int x, int i) {
  if (i < 4) {
    x -= T[i];
    return x * x * 3;
  }
  int t = x - 15;
  return x < 0 ? x * x : (t > 0 ? t * t : 0);
}

// Most depths only need a small sample of possible moves per step.
bool sample(int rounds, int visits, int samples) {
  for (int visit = 0; visit < visits; visit++) {
    copy(d, d + n, cur);
    for (int it = 0; it < rounds; it++) {
      int arr[n], k = 4, c = 0;
      for (int i = 0; i < 4; i++) {
        arr[i] = I[i];
        c += cost(cur[I[i]], i);
      }
      for (int j = 0; j < n; j++) {
        if (cur[j] > 0 && cur[j] < 15)
          continue;
        if (j == I[0] || j == I[1] || j == I[2] || j == I[3])
          continue;
        c += cost(cur[j], 4);
        arr[k++] = j;
      }

      if (!c) {

        emit();
        return true;
      }
      int bi = -1, bj = -1, m = INT_MAX, count = 0;
      int r = (it % 7 == 6) ? 350 : (c < 4 ? samples * 4 : samples);
      for (int rep = 0; rep < r; rep++) {
        int a = rng() % n, b = rng() % n;
        if (rng() % 3 == 0)
          (rng() % 2 ? a : b) = n - 1;
        if (a == b)
          continue;
        int q = 0;
        for (int h = 0; h < k; h++) {
          int j = arr[h];
          q += cost(cur[j] + B[a][j] - B[b][j], h);
          if (q > m)
            break;
        }
        if (q <= m) {
          if (q < m) {
            m = q;
            count = 0;
          }
          if (rng() % (++count) == 0) {
            bi = a;
            bj = b;
          }
        }
      }
      if (bi < 0)
        continue;
      for (int j = 0; j < n; j++)
        cur[j] += B[bi][j] - B[bj][j];
    }
  }

  return false;
}
// Near the upper endpoint evaluate all row pairs with bit masks.
// For a step delta in {-1,0,1}, twice the change in squared violation
// is linear in delta plus a multiple of delta^2. The latter counts XORs.
// An out-of-range digit gets two bits, a digit at an endpoint gets one.
struct Data {
  Mask a, b, c;
  int q;
};
Data rows[n];
bool scan() {
  constexpr int rounds = 150, visits = 2;
  for (int visit = 0; visit < visits; visit++) {
    copy(d, d + n, cur);
    int w = 1 + rng() % 4;
    for (int it = 0; it < rounds; it++) {
      int arr[800], deltas[800], k = 0, c = 0;
      for (int j = 0; j < n; j++) {
        if (which[j])
          continue;
        int t = cur[j];
        if (t > 0 && t < 15)
          continue;
        int old = t;
        t = t > 0 ? t - 15 : t;
        c += t * t;
        arr[k] = j;
        deltas[k++] = t ? 4 * t : (old == 0 ? -1 : 1);
        if (t) {
          arr[k] = j;
          deltas[k++] = 0;
        }
      }
      if (k > 192)
        break;
      int p = 0;
      for (int h = 0; h < 4; h++) {
        int t = cur[I[h]] - T[h];
        p += t * t;
      }

      if (!c && !p) {
        emit();
        return true;
      }
      if (it % 12 == 11)
        w = 1 + rng() % 4;
      for (int h = k; h < 3 * 64; h++)
        deltas[h] = 0;
      for (int i = 0; i < n; i++) {
        Mask ms[3] = {0, 0, 0};
        int q = 0;
        for (int h = 0; h < k; h++) {
          int x = B[i][arr[h]];
          ms[h / 64] |= Mask(x) << (h % 64);
          q += x * deltas[h];
        }
        for (int h = 0; h < 4; h++)
          q += 4 * w * B[i][I[h]] * (cur[I[h]] - T[h]);
        rows[i] = {ms[0], ms[1], ms[2], q};
      }
      int bi = 0, bj = 0, m = INT_MAX, count = 0;
      bool kick = (it % 7 == 6 || it % 13 == 12);
      if (!kick) {
        for (int a = 0; a < n; a++) {
          int qa = rows[a].q;
          for (int b = 0; b < a; b++) {
            int dif = qa - rows[b].q;
            int q = popcount(rows[a].a ^ rows[b].a) +
                    popcount(rows[a].b ^ rows[b].b) +
                    popcount(rows[a].c ^ rows[b].c) + 2 * w * H[a][b] -
                    abs(dif);
            if (q <= m) {
              if (q < m) {
                m = q;
                count = 0;
              }
              if (rng() % (++count) == 0) {
                bi = a;
                bj = b;
                if (dif > 0 || (dif == 0 && rng() % 2))
                  swap(bi, bj);
              }
            }
          }
        }
      }
      if (kick || (m >= 0 && count < 3)) {
        m = INT_MAX;
        for (int l = 0; l < 1500; l++) {
          int a = rng() % n, b = rng() % n;
          if (a == b)
            continue;
          int dif = rows[a].q - rows[b].q;
          int q = popcount(rows[a].a ^ rows[b].a) +
                  popcount(rows[a].b ^ rows[b].b) +
                  popcount(rows[a].c ^ rows[b].c) + 2 * w * H[a][b] - abs(dif);
          if (q < m) {
            m = q;
            bi = a;
            bj = b;
            if (dif > 0 || (dif == 0 && rng() % 2))
              swap(bi, bj);
          }
        }
      }
      for (int j = 0; j < n; j++)
        cur[j] += B[bi][j] - B[bj][j];
    }
  }
  return false;
}

int main(int argc, char **argv) {
  static_assert(sizeof(int) == 4);
  if (argc != 2)
    return 2;
  string mode(argv[1]);
  if (mode != "base" && mode != "last" && mode != "sample")
    return 2;
  auto get = [](int *data, int len) {
    return bool(cin.read(reinterpret_cast<char *>(data), 4 * len));
  };
  if (!get(I, 4) || !get(T, 4))
    return 2;
  for (int j : I) {
    if (j < 0 || j >= n)
      return 2;
    which[j] = 1;
  }
  for (int t : T)
    if (t < 0 || t > 15)
      return 2;
  for (int i = 0; i < n - 1; i++) {
    if (!get(B[i], n))
      return 2;
    for (int x : B[i])
      if (x != 0 && x != 1)
        return 2;
  }
  for (int a = 0; a < n; a++)
    for (int b = 0; b < n; b++)
      for (int j : I)
        H[a][b] += B[a][j] != B[b][j];
  for (int index = 0; get(d, n); index++) {
    for (int x : d)
      if (x < -100 || x > 100)
        return 2;
    if (mode == "base") {
      rng.seed(index);
      if (!sample(50, 2, 4000))
        return 1;
    } else {
      rng.seed(index + (mode == "last" ? 10 : 0));
      if (mode == "last" ? scan() : sample(45, 1, 3500))
        return 0;
    }
  }
  return mode == "base" ? 0 : 1;
}
