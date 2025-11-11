#!/bin/bash
#SBATCH --job-name=bagpipes_fit
#SBATCH --output=logs/fit_chunk_%a.out
#SBATCH --error=logs/fit_chunk_%a.err
#SBATCH --array=0-6
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=08:00:00

module load anaconda/3.11
source ~/.bash_profile
source ~/miniconda3/etc/profile.d/conda.sh
conda activate lukepipe

srun python scripts/pipes_array.py