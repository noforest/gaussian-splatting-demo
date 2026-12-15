#!/usr/bin/env bash
# Installe tout ce qu'il faut sur une machine Linux avec GPU NVIDIA, sans sudo.
# Environnement local dans demo/.env : Python 3.10, CUDA 12.4, gcc 12, torch 2.4.1.
# (gcc 12 local, car nvcc 12.4 refuse le gcc récent du système.)
set -euo pipefail
cd "$(dirname "$0")"
DEMO=$PWD

# 1. Code officiel des auteurs (sous-module épinglé) + nos repères
git -C .. submodule update --init --recursive
git -C gaussian-splatting apply --check ../patches/reperes_et_compteur.patch 2>/dev/null \
  && git -C gaussian-splatting apply ../patches/reperes_et_compteur.patch || echo "patch déjà appliqué"

# 2. micromamba + nvcc 12.4 + gcc 12
mkdir -p .tools
[ -x .tools/bin/micromamba ] || curl -sL https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xj -C .tools bin/micromamba
export MAMBA_ROOT_PREFIX=$DEMO/.tools/mamba
[ -x .env/bin/python ] || ./.tools/bin/micromamba create -y -p "$DEMO/.env" -c conda-forge \
  python=3.10 cuda-version=12.4 cuda-nvcc cuda-cudart-dev cuda-libraries-dev

# 3. torch + dépendances + extensions CUDA des auteurs (compilées pour le GPU présent)
E=$DEMO/.env
export PATH=$E/bin:$PATH CUDA_HOME=$E CC=$E/bin/x86_64-conda-linux-gnu-gcc CXX=$E/bin/x86_64-conda-linux-gnu-g++
python -m pip install -q torch==2.4.1 torchvision==0.19.1 --index-url https://download.pytorch.org/whl/cu124
python -m pip install -q plyfile tqdm opencv-python-headless joblib viser "numpy<2" setuptools wheel ninja
for m in diff-gaussian-rasterization simple-knn fused-ssim; do
  python -m pip install -q --no-build-isolation "./gaussian-splatting/submodules/$m"
done

# 4. Scène de démo : Tanks and Temples « truck » (page du projet 3DGS, 683 Mo)
if [ ! -d data/tandt/truck ]; then
  mkdir -p data && curl -sL -o data/tandt_db.zip \
    https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/datasets/input/tandt_db.zip
  unzip -q data/tandt_db.zip -d data && rm -f data/tandt_db.zip
fi

python -c "import torch, diff_gaussian_rasterization, simple_knn._C, fused_ssim, viser; \
assert torch.cuda.is_available(); print('Installation OK :', torch.cuda.get_device_name())"
