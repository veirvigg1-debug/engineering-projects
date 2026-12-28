# Airflow Network & CFD

[Portfolio demonstration](https://veirvigg.netlify.app/#airflow)

Reduced-order four-branch duct network; independent fully developed square duct numerical benchmark. Not a recovered Aspen or Fluent execution.

See the included study files and published case study.

To regenerate numerical results, install the root Python requirements, change into this directory and run:

```sh
python airflow_study.py
python duct_cfd.py
```

This is a conceptual engineering model. Outputs are computed under stated assumptions, not industrial validation or construction approval. No physical product safety or commercial performance is claimed.
