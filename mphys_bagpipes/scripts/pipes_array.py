import os
import numpy as np
from astropy.io import fits
import bagpipes as pipes

# Filters used for photometry
ls10_filt_list = [
    "lsfilters/r.pb", "lsfilters/g.pb", "lsfilters/z.pb",
    "lsfilters/WISE_W1.dat", "lsfilters/WISE_W2.dat"
]

def load_test(ID):
    """Load photometry and errors for one galaxy ID from the fits catalogue."""
    with fits.open("xfob_galaxies.fits") as hdul:
        data = hdul[1].data

        # ID assumed 1-indexed, convert to zero-index for array access
        row = int(ID) - 1

        fluxes = np.array([
            data[row]['dered_flux_r'],
            data[row]['dered_flux_g'],
            data[row]['dered_flux_z'],
            data[row]['dered_flux_w1'],
            data[row]['dered_flux_w2']
        ])

        ivars = np.array([
            data[row]['flux_ivar_r'],
            data[row]['flux_ivar_g'],
            data[row]['flux_ivar_z'],
            data[row]['flux_ivar_w1'],
            data[row]['flux_ivar_w2']
        ])

        fluxerrs = 1 / np.sqrt(ivars)
        fluxerrs[ivars <= 0] = 9.9e99

        photometry = np.c_[fluxes, fluxerrs]

        # Set error huge for missing fluxes
        for i in range(len(photometry)):
            if photometry[i, 0] == 0.:
                photometry[i, :] = [0., 9.9e99]

        return photometry

def load_redshifts(IDs):
    """Load redshifts for multiple galaxy IDs."""
    with fits.open("xfob_galaxies.fits") as hdul:
        data = hdul[1].data
        redshifts = np.array([data[int(ID) - 1]['Z'] for ID in IDs])
    return redshifts

def main():
    # Read Slurm task ID (default 0 for testing locally)
    task_id = int(os.environ.get("SLURM_ARRAY_TASK_ID", 0))

    # All galaxy IDs (1 to 673)
    all_IDs = np.arange(1, 674)

    # Split into chunks of 100
    chunk_size = 100
    chunks = [all_IDs[i:i + chunk_size] for i in range(0, len(all_IDs), chunk_size)]

    # Get IDs for this task
    IDs = chunks[task_id]

    print(f"Running fit_catalogue on IDs: {IDs}")

    # Load redshifts
    redshift_array = load_redshifts(IDs)

    # Define model parameters
    exp = {
        "age": (0.1, 15.),
        "tau": (0.3, 10.),
        "massformed": (1., 15.),
        "metallicity": (0., 2.5)
    }
    dust = {
        "type": "Calzetti",
        "Av": (0., 2.)
    }
    fit_instructions = {
        "redshift": (0., 1.),
        "exponential": exp,
        "dust": dust
    }

    # Unique run name for output
    run_name = f"xfob_cat_chunk_{task_id}"

    # Run the catalogue fit
    fit_cat = pipes.fit_catalogue(
        IDs,
        fit_instructions,
        load_test,
        spectrum_exists=False,
        cat_filt_list=ls10_filt_list,
        run=run_name,
        redshifts=redshift_array,
        make_plots=False
    )

    fit_cat.fit(verbose=False, sampler="nautilus")

if __name__ == "__main__":
    main()

