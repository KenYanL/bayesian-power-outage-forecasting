data {
  int<lower=1> N;
  int<lower=1> K;
  matrix[N, K] X;
  array[N] int<lower=0> y;
  real intercept_center;
  real<lower=0> intercept_scale;
  real<lower=0> coefficient_scale;
  real<lower=0> log_phi_scale;
}
parameters {
  real beta0;
  vector[K] beta;
  real log_phi;
}
transformed parameters {
  real<lower=0> phi = exp(log_phi);
}
model {
  beta0 ~ normal(intercept_center, intercept_scale);
  beta ~ normal(0, coefficient_scale);
  log_phi ~ normal(0, log_phi_scale);
  y ~ neg_binomial_2_log_glm(X, beta0, beta, phi);
}
