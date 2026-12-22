cd /home/claude/amer/src;EM=/home/claude/amer/embree; g++ -O3 -march=native -ffast-math -fopenmp -std=c++17 rt.cpp -I$EM/include -L$EM/lib -lembree4 -ltbb -Wl,-rpath,$EM/lib -o ../rt 2>&1 | grep error; python3 build.py | tail -1; rm -f ../bin/ao.bin; python3 -c "
import numpy as np;np.load('../bin/G.npy').astype(np.float32).tofile('../bin/G.f32')"
