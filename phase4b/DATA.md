# Phase 4B | JST data provenance and prescore support

The official R6 Stata download was obtained twice, with matching SHA-256 `b0ebb74a8d1b5b1bc9033fc46a6dcc578736afff8ce1e1086b7840f2649e79b3`. The archive has 2,718 country-years for 18 countries, 1870–2020. Country-level counts, coverage bounds, gaps, and closure or reconstruction tags are in [manifest.json](manifest.json). Canada and Ireland have FX observations but no usable R6 dividend yields or equity total returns. Coverage alone makes them ineligible. Elsewhere, older valuation coverage is often shorter than FX coverage. The two published zero annual returns are both before the evaluation period. The coverage code adds no zero returns and fills no input gaps. [JST database](https://www.macrohistory.net/database/) · [R6 data definitions and country sources](https://www.macrohistory.net/app/download/9834516169/JST_documentationR6.pdf?t=1676279836)

The annual USD convention is `(1 + local total return) × previous xrusd / current xrusd`, where `xrusd` is local currency per USD and equals 1 on every U.S. row. The original returns appendix describes actual market closures, reconstructions and multi-year observations. Examples include Japanese closure gaps in 1946–47, the Dutch 1944–46 interruption and the Portuguese reconstruction around 1975. Provider flags plus fixed documented country-year ranges track these limitations. The primary support audit identifies two complete five-year country-window paths containing tagged return years. The strict audit excludes those paths and removes tagged observations from the historical inputs. [JST returns appendix, tables 27, 28, 30, 31 and 33](https://www.macrohistory.net/app/download/9834516469/RORE_documentation.pdf?t=1614633099)

## R5 availability and limits

The former publisher Excel URL returns the same bytes as the current R6 Excel download, and the old Stata host returned HTTP 503. An R5-labelled workbook is downloadable from Nils Blossey's published replication archive on Harvard Dataverse. Its deposited MD5 matched, and repeated downloads matched SHA-256 `cda240da311838f44dd8df240c818aed5201781958f845e46b8fe996be3d96d1`. Two separate version-pinned research mirrors have identical decoded country-year keys, required values and closure flags despite differing workbook bytes. [Pinned sources and corroborating mirrors](sources.json) · [Dataverse deposit](https://doi.org/10.7910/DVN/YLYF9K)

The archived copy contains Ireland rows with 51 observed yields and returns, while the publisher's R6 notes describe Ireland as an addition. It is a reproducible archived comparator with uncertain publisher-original provenance. Dom must accept that limitation for the registered edition diagnostic to proceed. The parent Dataverse record displays CC0, while the workbook includes the JST BY-NC-SA notice. For this work the workbook is treated as JST-licensed. Across 2,664 shared country-year keys, the QC comparison found no changes above the numeric tolerance among jointly observed yields or local equity returns. It found eight FX revisions among 2,611 common FX observations. The availability differences, including Ireland, are recorded separately. Returns and yield data in the archived workbook end in 2015 even though its calendar and FX extend to 2017. No return path is scored in this audit.

## Calendar support before scoring

| Panel | Scoreable calendar windows | Nominal matched country-windows |
| --- | ---: | ---: |
| R6 five-year primary | 14 | 215 |
| R6 five-year closure exclusion | 14 | 213 |
| R6 ten-year descriptive, overlapping | 13 | 199 |
| R5 and R6 five-year matched, conditional on archive acceptance | 13 | 199 |

The primary panel contains 13–16 matched countries per calendar window. Its 215 nominal observations are distributed over 14 nonoverlapping five-year windows and seven fixed ten-year bootstrap blocks. These counts do not establish independence or precision. The ten-year windows overlap and are descriptive. [Machine-readable support audit](support.json)

## Attribution and reproducibility

Use this source for noncommercial research under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) and the [publisher's terms](https://www.macrohistory.net/database/licence-terms/). The raw data, documentation PDFs, and country-year derivatives stay outside the repository. The project-generated manifest, support audit, and any future JST-derived aggregate tables carry that same licence to the extent copyright or database rights apply. Attribution and licence terms concern the data and derivative material. Repository software is separate and receives no licence change. No additional downstream restriction is imposed.

- Jordà, Òscar, Moritz Schularick, and Alan M. Taylor (2017). “Macrofinancial History and the New Business Cycle Facts.” *NBER Macroeconomics Annual 2016*, vol. 31, edited by Martin Eichenbaum and Jonathan A. Parker, University of Chicago Press. [DOI](https://doi.org/10.1086/690241)
- Jordà, Òscar, Katharina Knoll, Dmitry Kuvshinov, Moritz Schularick, and Alan M. Taylor (2019). “The Rate of Return on Everything, 1870–2015.” *Quarterly Journal of Economics* 134(3), 1225–1298. [DOI](https://doi.org/10.1093/qje/qjz012)
- Blossey, Nils (2025). “Replication Data for: Austerity and Social Spending: Estimating the Long-Run Effects of Fiscal Adjustment.” Harvard Dataverse, V1. Source of the archived R5 workbook. [DOI](https://doi.org/10.7910/DVN/YLYF9K)

Use CPython 3.12, root `requirements.txt`, `phase4b/requirements-qc.txt` for the archived Excel dependency, and curl for acquisition. Run from the repository root with a source directory outside the repository. A digest mismatch fails before decoding. To reproduce the reports offline, omit `--fetch` and supply the original byte-identical archives in the source directory. The report directory can be scratch space so a check cannot overwrite the committed prescore receipt.

```sh
python -m pip install -r requirements.txt -r phase4b/requirements-qc.txt
python -m unittest -q phase4b.test_qc
python -m phase4b.qc ../phase4b-jst-pinned ../phase4b-qc-recheck --fetch
```
