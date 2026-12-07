# Model Serving Monitoring
Model serving monitoring ensures that deployed ML systems remain operationally healthy and maintain reliable predictive performance.

Monitoring is divided into two main categories: **service monitoring**, which evaluates the health of the serving infrastructure, and **ML monitoring**, which assesses the model's predictive behavior.

## 1. Service Monitoring
**Service monitoring** tracks software engineering metrics to ensure that the system serving the model remains healthy, available, and responsive.

It focuses on four key metrics:
* **Request Rate**: The number of requests the service processes per second.
* **Latency**: The time required to process and respond to a request.
* **Error Rate**: The percentage of requests that fail.
* **Resource Utilization**: The amount of CPU, memory, and GPU resources consumed by the service.

![Service Monitoring](imgs/26_service_monitoring.png)

These metrics are evaluated against predefined **Service Level Objectives (SLOs)**, which specify measurable performance and availability targets.

For example, an SLO might require that 99% of requests have a latency below 200 ms.

When service performance violates these targets, monitoring systems can trigger alerts to notify the team.

![SLOs](imgs/27_slos.png)

## 2. ML Monitoring
**ML monitoring** evaluates whether a deployed model continues to produce reliable predictions over time.

Unlike service monitoring, which focuses on operational health, ML monitoring detects changes in predictive behavior that may occur even when the service is functioning correctly.

Because ground-truth labels are often delayed or unavailable, ML monitoring relies on **proxy signals**—indirect indicators used to estimate potential changes in model performance.

Key proxy signals include:
* **Prediction Confidence**: A decline in the model's average confidence may indicate difficulty handling new or unfamiliar data.
* **Class Distributions**: Changes in the proportions of predicted classes may indicate shifts in real-world data compared to the training distribution.

![Proxy Signals](imgs/28_proxy_signals.png)

Monitoring these signals helps identify potential model performance degradation even when direct accuracy measurements are unavailable.

## 3. Common Observability Tools for MLOps
* Prometheus
* Loki
* Grafana

## 4. Key Terms
* **FastAPI**: A modern, high-performance web framework for building APIs with Python.
* **Prometheus**: An open-source systems monitoring and alerting toolkit that collects metrics at regular intervals and stores them as time-series data.
* **Grafana**: An open-source platform for monitoring and observability that allows you to query, visualize, alert on, and understand your metrics.
* **Instrumentation**: The process of adding code to an application to generate and expose monitoring data, such as metrics.
* **Metrics Endpoint**: A specific URL path on an application that exposes its collected metrics in a format that monitoring systems like Prometheus can understand.
* **Standard API Metrics**: Common performance indicators for a web service, such as request latency, error rates, and request counts.
* **Custom Model Metrics**: Application-specific metrics that provide insight into the behavior of a machine learning model, such as prediction confidence scores or the distribution of predicted classes.