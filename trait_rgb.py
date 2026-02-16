"""
This script is used to plot multi-traits composition of trait maps.
Modified based on CA_VAL/Trait_map_RGB_comp.py
Ting Zheng
20241105
"""

import gdal, osr
import glob
import numpy as np
from skimage import exposure
from itertools import combinations
import matplotlib.pyplot as plt


# functions:
def stack_rgb(file_ls, bands_t, bands_sd):
    """

    Args:
        file_ls: full directory and img names for R, G, B
        bands_t: band to use for the trait (starting from 1, gdal standard)
        bands_sd: band to use for the sd of the trait

    Returns: the stacked rgb imgs as np array([row, col, bands])

    """

    def GetExtent(gt, cols, rows):
        ''' Return list of corner coordinates from a geotransform

            @type gt:   C{tuple/list}
            @param gt: geotransform
            @type cols:   C{int}
            @param cols: number of columns in the dataset
            @type rows:   C{int}
            @param rows: number of rows in the dataset
            @rtype:    C{[float,...,float]}
            @return:   coordinates of each corner
        '''
        ext = []
        xarr = [0, cols]
        yarr = [0, rows]

        for px in xarr:
            for py in yarr:
                x = gt[0] + (px * gt[1]) + (py * gt[2])
                y = gt[3] + (px * gt[4]) + (py * gt[5])
                ext.append([x, y])
            yarr.reverse()
        return ext

    # get file name:
    for i, file in enumerate(file_ls):
        ref = gdal.Open(file)
        # get the trait
        arr = ref.GetRasterBand(bands_t[i])
        arr = arr.ReadAsArray()
        # get the sd
        sd = ref.GetRasterBand(bands_sd[i])
        sd = sd.ReadAsArray()
        # calculate uncertainty:
        delta = abs(sd / arr)
        mask = arr == -9999
        delta[mask] = -9999
        arr = arr.reshape((arr.shape[0], arr.shape[1], 1))
        delta = delta.reshape((delta.shape[0], delta.shape[1], 1))

        if i == 0:
            traitRGB = arr
            deltaRGB = delta
            gt = ref.GetGeoTransform()
            cols = ref.RasterXSize
            rows = ref.RasterYSize
            ext = GetExtent(gt, cols, rows)
            extent = [int(ext[0][0]), int(ext[2][0]), int(ext[1][1]), int(ext[0][1])]
        else:
            traitRGB = np.concatenate((traitRGB, arr), axis=2)
            deltaRGB = np.concatenate((deltaRGB, delta), axis=2)

    return traitRGB, deltaRGB, extent


def img_resclaing(rgbArray, ls_pct=5, ranges={}, key_ls=[]):
    """
    rescaling image based on input linear cut or min/max ranges
    Args:
        rgbArray: original image
        ls_pct: linear cut percent
        ranges: min/max cuts dictionary
        key_ls: keys used in ranges

    Returns:

    """
    if len(ranges) > 0:
        img_rescale = np.copy(rgbArray)
        for i, key in enumerate(key_ls):
            img_rescale[:, :, i] = exposure.rescale_intensity(rgbArray[:, :, i],
                                                              in_range=(ranges[key][0], ranges[key][1]))
    else:
        pLow, pHigh = np.percentile(rgbArray[~np.isnan(rgbArray)], (ls_pct, 100 - ls_pct))
        img_rescale = exposure.rescale_intensity(rgbArray, in_range=(pLow, pHigh))

    return img_rescale


def ReprojectCoords(coords, src, tgt):
    ''' Reproject a list of x,y coordinates.

        @type geom:     C{tuple/list}
        @param geom:    List of [[x,y],...[x,y]] coordinates
        @type src:  int
        @param src: EPSG number for the src coords
        @type tgt:  int
        @param tgt: EPSG number for the tgt coords
        @rtype:         C{tuple/list}
        @return:        List of transformed [[x,y],...[x,y]] coordinates
    '''
    trans_coords = []
    src_srs = osr.SpatialReference()
    src_srs.ImportFromEPSG(src)
    tgt_srs = osr.SpatialReference()
    tgt_srs.ImportFromEPSG(tgt)

    transform = osr.CoordinateTransformation(src_srs, tgt_srs)
    for x, y in coords:
        x, y, z = transform.TransformPoint(x, y)
        trans_coords.append([x, y])
    return trans_coords


# plotting functions:
def plot_aop_rgb(rgbArray, ls_pct=5, plot_title='', ranges=[]):
    if len(ranges) > 0:
        img_rescale = np.copy(rgbArray)
        for i in np.arange(ranges.shape[0]):
            img_rescale[:, :, i] = exposure.rescale_intensity(rgbArray[:, :, i], in_range=(ranges[i][0], ranges[i][1]))
    else:
        pLow, pHigh = np.percentile(rgbArray[~np.isnan(rgbArray)], (ls_pct, 100 - ls_pct))
        img_rescale = exposure.rescale_intensity(rgbArray, in_range=(pLow, pHigh))
    fig = plt.figure(figsize=(8, 12))
    plt.imshow(img_rescale)  # , extent=ext)
    # plt.title(plot_title + '\n Linear ' + str(ls_pct) + '% Contrast Stretch')
    plt.title(plot_title)
    ax = plt.gca()
    ax.ticklabel_format(useOffset=False, style='plain')  # do not use scientific notation #
    rotatexlabels = plt.setp(ax.get_xticklabels(), rotation=90)  # rotate x tick labels 90 degree

    return fig


# -------------------------- Main ----------------------------------------------------------------------------
# directories:
dir_in = r'D:\GoogleDrive\ForOthers\Phil_2025AGU\fft_selected_traits_cut_agu'
dir_out = r'D:\GoogleDrive\ForOthers\Phil_2025AGU\maps'
# parameters:
# year_ls = ['20220228', '20220322', '20220405', '20220420', '20220503', '20220517']  #  '20220308'
year_ls = ['f090706t01p00r10', 'f090728t01p00r08', 'f100825t01p00r08', 'f080709t01p00r11']
names = ['GreenRidge', 'Adirondacks', 'UtahAspen', 'BlackhawkIsland']
# src_win_dict = {
#     "f090706t01p00r10_rfl_v1i_img":[15,650,600,1200],  #Green Ridge, MD
#     "f090728t01p00r08_rfl_v1i_img":[50,10000,600,1200], # Adirondacks, NY
#     "f100825t01p00r08_rfl_v1j_img": [90,1190,600,1200], # Utah Aspen
#     "f080709t01p00r11_rfl_v1h_img":[40,2,600,1200]  # Blackhawk Island, WI
#     }
# traitss_ls = ['Nitrogen', 'LMA', 'Chlorophylls_area', 'NSC', 'Phenolics']
traits = ['LMA', 'NSC', 'Nitrogen']
# traits_comb = [['chl_area', 'LMA', 'phenolics_mg_g']] #[['LMA', 'phenolics_mg_g', 'nitrogen']] #, ['Phenolics', 'Nitrogen', 'NSC']
traits_comb = [['LMA', 'NSC', 'Nitrogen']]
# Using combinations to get all possible combinations of traits C5_3
# traits_comb = combinations(traits_ls, 3)
# traits_comb = list(traits_comb)
# range (to keep consistency of the maps, assign same ranges for different data):
# ranges = {'Chlorophylls_area': [30, 70], 'NSC': [150, 350], 'LMA': [0, 330], 'Nitrogen': [10, 32],
#           'Phenolics': [40, 120]}
# ranges = {'chl_area': [25, 60], 'NSC_DS': [100, 350], 'LMA': [0, 350], 'Nitrogen_perc': [0.8, 3.5],
#           'Phenolics_DS': [30, 120], 'nitrogen': [8, 35], 'phenolics_mg_g': [30, 120]}
# sd_ranges = {'Chlorophylls_area': [0.02, 0.25], 'NSC': [0.02, 0.25], 'LMA': [0.02, 0.25], 'Nitrogen': [0.02, 0.25],
#              'Phenolics': [0.02, 0.25]}

# FFT region
ranges = {'Chlorophylls_area': [30, 70], 'NSC': [150, 250], 'LMA': [30, 150], 'Nitrogen': [5, 30],
          'Phenolics': [40, 120]}



mask = False
# dir_mask = r'D:\shift_traits\rgb_mosaic'
# f_mask = gdal.Open(f'{dir_mask}/ndvi_shadow_mask_updated')
# ds_mask = f_mask.GetRasterBand(1).ReadAsArray()
# dir_ocean = r'D:\shift_traits\landmask'
# f_ocean = gdal.Open(f'{dir_ocean}/ocean_layer')
# ds_ocean = f_ocean.GetRasterBand(1).ReadAsArray()
# ds_mask = (ds_ocean == 0 ) & (ds_mask == 1)



# one image per plot
fontsize = 18
for x in np.arange(len(traits_comb)):
    traits = traits_comb[x]
    for i, yr in enumerate(year_ls):
        # plt.style.use('dark_background')
        # fig1.subplots_adjust(wspace=0)
        # fig2, axes2 = plt.subplots(nrows=1, ncols=6, figsize=(26, 6), sharey=True)
        # fig1.subplots_adjust(wspace=0.01)
        # dir_t = f'{dir_in}/{yr}'
        dir_t = dir_in
        print('Now plotting date: ' + yr)
        # create filepaths for the trait maps:
        file_path = []
        for t in traits:
            fn = glob.glob(f'{dir_t}/{yr}_*_{t}_cut')
            file_path.append(fn[0])

        # band used in the imgs:
        bands_t = [1, 1, 1]
        bands_sd = [2, 2, 2]
        # stack the img:
        t_rgb, delta_rgb, extent = stack_rgb(file_path, bands_t, bands_sd)

        # apply NDVI mask:
        # fn = glob.glob(dir_t + '/*NDVI_30m')
        # fn = fn[0]
        # fndvi = gdal.Open(fn)
        # ndvi = fndvi.GetRasterBand(1)
        # ndvi = ndvi.ReadAsArray()
        # # filter with ndvi:
        # row, col = np.where(ndvi < 0.3)
        # t_rgb[row, col, :] = np.nan
        # delta_rgb[row, col, :] = np.nan

        if mask:
            row, col = np.where(~ds_mask)
            t_rgb[row, col, :] = np.nan
            delta_rgb[row, col, :] = np.nan

        # deal with -9999:
        index = t_rgb[:, :, :] == -9999
        t_rgb[index] = np.nan
        delta_rgb[index] = np.nan
        # get index with all np.nan data:
        index = np.isnan(t_rgb)
        t_mask = np.isnan(t_rgb).any(axis=-1)

        ####---------------------- Plotting ----------------------------------------------
        # rescale the img:
        t_rescale = img_resclaing(t_rgb, ranges=ranges, key_ls=traits)
        # delta_rescale = img_resclaing(delta_rgb, ranges=sd_ranges, key_ls=traits)
        del  t_rgb, delta_rgb
        fig1, axes1 = plt.subplots(nrows=1, ncols=1, figsize=(6, 6), sharey=True)
        # if plotting in white:
        t_rescale[index] = 1
        axes1.imshow(t_rescale)
        # axes1.imshow(t_rescale, extent=extent)
        # if plotting np.nan as transparent
        # t_rescale_masked = np.ma.array(t_rescale, mask=np.repeat(t_mask[:, :, None], 3, axis=2))
        # axes1.imshow(t_rescale_masked, extent=extent)
        #####
        # title and ticks
        # axes1.set_title(yr, fontsize=fontsize)
        # axes1[i].set_xticks([240000, 280000, 320000])
        axes1.set_xticks([])
        axes1.set_yticks([])

        # axes1[i].set_xticklabels(axes1[i].get_xticks(), rotation=45)
        # axes1[i].set_facecolor('k')
        # axes2[i].imshow(delta_rescale, extent=extent)
        # axes2[i].set_title(box)
        # axes2[i].set_xticks([240000, 280000, 320000])
        # axes2[i].set_xticklabels(axes2[i].get_xticks(), rotation=45)
        # axes2[i].set_facecolor('k')

        # remove the frame:
        axes1.spines['top'].set_visible(False)
        axes1.spines['right'].set_visible(False)
        axes1.spines['bottom'].set_visible(False)
        axes1.spines['left'].set_visible(False)

        # fig1.tight_layout()
        # fig2.tight_layout()
        # fig1.text(0.5, 0.04, 'Easting (m)', ha='center')
        # fig1.text(0.04, 0.5, 'Northing (m)', va='center', rotation='vertical')
        # fig2.text(0.5, 0.04, 'Easting (m)', ha='center')
        # fig2.text(0.04, 0.5, 'Northing (m)', va='center', rotation='vertical')
        # fig1.suptitle('+'.join(traits))
        # fig2.suptitle('Trait Uncertainty: ' + '+'.join(traits))

        plt.tight_layout()
        fig1.savefig(dir_out + '/' + '_'.join(traits) + '_' + names[i] + '.png', dpi=300, transparent=True)
        # fig2.savefig(dir_out + '/' + '_'.join(traits) + '_uncertainty.png', dpi=200)
        plt.close(fig1)
        # plt.close(fig2)


