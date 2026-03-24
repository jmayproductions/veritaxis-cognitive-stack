"""
Statistics Engine
==================

Comprehensive statistics and probability computation including
descriptive statistics, distributions, hypothesis testing, and regression.

Features:
- Descriptive statistics (mean, median, mode, variance, etc.)
- Probability distributions
- Hypothesis testing
- Regression analysis
- Correlation measures
- Bayesian inference
- Sampling methods
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union, Callable
import math
import random
from collections import Counter


class DistributionType(Enum):
    """Types of probability distributions"""
    NORMAL = "normal"
    BINOMIAL = "binomial"
    POISSON = "poisson"
    EXPONENTIAL = "exponential"
    UNIFORM = "uniform"
    T_DISTRIBUTION = "t_distribution"
    CHI_SQUARE = "chi_square"
    F_DISTRIBUTION = "f_distribution"
    BETA = "beta"
    GAMMA = "gamma"


class TestType(Enum):
    """Types of hypothesis tests"""
    Z_TEST = "z_test"
    T_TEST = "t_test"
    T_TEST_PAIRED = "t_test_paired"
    T_TEST_TWO_SAMPLE = "t_test_two_sample"
    CHI_SQUARE = "chi_square"
    ANOVA = "anova"
    F_TEST = "f_test"
    MANN_WHITNEY = "mann_whitney"
    WILCOXON = "wilcoxon"


class RegressionType(Enum):
    """Types of regression"""
    LINEAR = "linear"
    MULTIPLE = "multiple"
    POLYNOMIAL = "polynomial"
    LOGISTIC = "logistic"
    RIDGE = "ridge"
    LASSO = "lasso"


@dataclass
class DescriptiveStats:
    """Descriptive statistics result"""
    count: int
    mean: float
    median: float
    mode: Optional[float]
    variance: float
    std_dev: float
    min_val: float
    max_val: float
    range_val: float
    q1: float
    q3: float
    iqr: float
    skewness: float
    kurtosis: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'count': self.count,
            'mean': round(self.mean, 6),
            'median': self.median,
            'mode': self.mode,
            'variance': round(self.variance, 6),
            'std_dev': round(self.std_dev, 6),
            'min': self.min_val,
            'max': self.max_val,
            'range': self.range_val,
            'Q1': self.q1,
            'Q3': self.q3,
            'IQR': self.iqr,
            'skewness': round(self.skewness, 4),
            'kurtosis': round(self.kurtosis, 4)
        }


@dataclass
class Distribution:
    """Probability distribution"""
    dist_type: DistributionType
    parameters: Dict[str, float]
    
    def pdf(self, x: float) -> float:
        """Probability density function"""
        if self.dist_type == DistributionType.NORMAL:
            mu = self.parameters.get('mean', 0)
            sigma = self.parameters.get('std', 1)
            return (1 / (sigma * math.sqrt(2 * math.pi))) * \
                   math.exp(-0.5 * ((x - mu) / sigma) ** 2)
        
        elif self.dist_type == DistributionType.EXPONENTIAL:
            lam = self.parameters.get('lambda', 1)
            if x < 0:
                return 0
            return lam * math.exp(-lam * x)
        
        elif self.dist_type == DistributionType.UNIFORM:
            a = self.parameters.get('a', 0)
            b = self.parameters.get('b', 1)
            if a <= x <= b:
                return 1 / (b - a)
            return 0
        
        return 0
    
    def cdf(self, x: float) -> float:
        """Cumulative distribution function"""
        if self.dist_type == DistributionType.NORMAL:
            mu = self.parameters.get('mean', 0)
            sigma = self.parameters.get('std', 1)
            return 0.5 * (1 + math.erf((x - mu) / (sigma * math.sqrt(2))))
        
        elif self.dist_type == DistributionType.EXPONENTIAL:
            lam = self.parameters.get('lambda', 1)
            if x < 0:
                return 0
            return 1 - math.exp(-lam * x)
        
        elif self.dist_type == DistributionType.UNIFORM:
            a = self.parameters.get('a', 0)
            b = self.parameters.get('b', 1)
            if x < a:
                return 0
            elif x > b:
                return 1
            return (x - a) / (b - a)
        
        return 0
    
    def mean(self) -> float:
        """Expected value"""
        if self.dist_type == DistributionType.NORMAL:
            return self.parameters.get('mean', 0)
        elif self.dist_type == DistributionType.EXPONENTIAL:
            return 1 / self.parameters.get('lambda', 1)
        elif self.dist_type == DistributionType.UNIFORM:
            a = self.parameters.get('a', 0)
            b = self.parameters.get('b', 1)
            return (a + b) / 2
        elif self.dist_type == DistributionType.BINOMIAL:
            n = self.parameters.get('n', 1)
            p = self.parameters.get('p', 0.5)
            return n * p
        elif self.dist_type == DistributionType.POISSON:
            return self.parameters.get('lambda', 1)
        return 0
    
    def variance(self) -> float:
        """Variance"""
        if self.dist_type == DistributionType.NORMAL:
            return self.parameters.get('std', 1) ** 2
        elif self.dist_type == DistributionType.EXPONENTIAL:
            return 1 / (self.parameters.get('lambda', 1) ** 2)
        elif self.dist_type == DistributionType.UNIFORM:
            a = self.parameters.get('a', 0)
            b = self.parameters.get('b', 1)
            return (b - a) ** 2 / 12
        elif self.dist_type == DistributionType.BINOMIAL:
            n = self.parameters.get('n', 1)
            p = self.parameters.get('p', 0.5)
            return n * p * (1 - p)
        elif self.dist_type == DistributionType.POISSON:
            return self.parameters.get('lambda', 1)
        return 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'type': self.dist_type.value,
            'parameters': self.parameters,
            'mean': self.mean(),
            'variance': self.variance()
        }


@dataclass
class HypothesisTest:
    """Hypothesis test result"""
    test_type: TestType
    statistic: float
    p_value: float
    alpha: float
    reject_null: bool
    null_hypothesis: str
    alternative_hypothesis: str
    confidence_interval: Optional[Tuple[float, float]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'test': self.test_type.value,
            'statistic': round(self.statistic, 4),
            'p_value': round(self.p_value, 6),
            'alpha': self.alpha,
            'reject_null': self.reject_null,
            'H0': self.null_hypothesis,
            'H1': self.alternative_hypothesis,
            'CI': self.confidence_interval
        }


@dataclass
class Regression:
    """Regression analysis result"""
    regression_type: RegressionType
    coefficients: List[float]
    intercept: float
    r_squared: float
    adjusted_r_squared: float
    std_error: float
    residuals: List[float] = field(default_factory=list)
    
    def predict(self, x: Union[float, List[float]]) -> float:
        """Make prediction"""
        if isinstance(x, (int, float)):
            return self.intercept + self.coefficients[0] * x
        else:
            return self.intercept + sum(c * xi for c, xi in zip(self.coefficients, x))
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'type': self.regression_type.value,
            'coefficients': self.coefficients,
            'intercept': round(self.intercept, 6),
            'r_squared': round(self.r_squared, 4),
            'adjusted_r_squared': round(self.adjusted_r_squared, 4),
            'std_error': round(self.std_error, 6)
        }


@dataclass
class Correlation:
    """Correlation analysis result"""
    pearson_r: float
    spearman_rho: float
    p_value: float
    interpretation: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'pearson_r': round(self.pearson_r, 4),
            'spearman_rho': round(self.spearman_rho, 4),
            'p_value': round(self.p_value, 6),
            'interpretation': self.interpretation
        }


@dataclass
class BayesianInference:
    """Bayesian inference result"""
    prior: Distribution
    likelihood: str
    posterior: Distribution
    credible_interval: Tuple[float, float]
    map_estimate: float  # Maximum a posteriori
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'prior': self.prior.to_dict(),
            'posterior': self.posterior.to_dict(),
            'credible_interval': self.credible_interval,
            'MAP': self.map_estimate
        }


class SamplingMethods:
    """Statistical sampling methods"""
    
    @staticmethod
    def simple_random(population: List[Any], n: int) -> List[Any]:
        """Simple random sampling"""
        return random.sample(population, min(n, len(population)))
    
    @staticmethod
    def stratified(
        population: Dict[str, List[Any]],
        n: int,
        proportional: bool = True
    ) -> Dict[str, List[Any]]:
        """Stratified sampling"""
        total = sum(len(stratum) for stratum in population.values())
        samples = {}
        
        for stratum_name, stratum in population.items():
            if proportional:
                stratum_n = round(n * len(stratum) / total)
            else:
                stratum_n = n // len(population)
            
            samples[stratum_name] = random.sample(stratum, min(stratum_n, len(stratum)))
        
        return samples
    
    @staticmethod
    def bootstrap(data: List[float], n_samples: int = 1000) -> List[List[float]]:
        """Bootstrap resampling"""
        n = len(data)
        return [[random.choice(data) for _ in range(n)] for _ in range(n_samples)]
    
    @staticmethod
    def monte_carlo(
        func: Callable[[], float],
        n_simulations: int = 10000
    ) -> Dict[str, float]:
        """Monte Carlo simulation"""
        results = [func() for _ in range(n_simulations)]
        return {
            'mean': sum(results) / len(results),
            'std': math.sqrt(sum((x - sum(results)/len(results))**2 for x in results) / len(results)),
            'min': min(results),
            'max': max(results)
        }


class StatisticsEngine:
    """
    Main statistics computation engine.
    
    Provides descriptive statistics, probability distributions,
    hypothesis testing, regression, and correlation analysis.
    
    Usage:
        engine = StatisticsEngine()
        stats = engine.describe([1, 2, 3, 4, 5])
        print(stats.mean)  # 3.0
    """
    
    def __init__(self):
        self.sampling = SamplingMethods()
    
    def describe(self, data: List[float]) -> DescriptiveStats:
        """
        Compute descriptive statistics for a dataset.
        
        Args:
            data: List of numeric values
            
        Returns:
            DescriptiveStats object
        """
        n = len(data)
        if n == 0:
            raise ValueError("Cannot compute statistics on empty data")
        
        sorted_data = sorted(data)
        
        # Mean
        mean = sum(data) / n
        
        # Median
        if n % 2 == 0:
            median = (sorted_data[n//2 - 1] + sorted_data[n//2]) / 2
        else:
            median = sorted_data[n//2]
        
        # Mode
        counter = Counter(data)
        mode_count = max(counter.values())
        modes = [k for k, v in counter.items() if v == mode_count]
        mode = modes[0] if len(modes) == 1 else None
        
        # Variance and std dev
        variance = sum((x - mean) ** 2 for x in data) / n
        std_dev = math.sqrt(variance)
        
        # Range
        min_val = sorted_data[0]
        max_val = sorted_data[-1]
        range_val = max_val - min_val
        
        # Quartiles
        q1 = self._percentile(sorted_data, 25)
        q3 = self._percentile(sorted_data, 75)
        iqr = q3 - q1
        
        # Skewness
        if std_dev > 0:
            skewness = sum(((x - mean) / std_dev) ** 3 for x in data) / n
        else:
            skewness = 0
        
        # Kurtosis (excess)
        if std_dev > 0:
            kurtosis = sum(((x - mean) / std_dev) ** 4 for x in data) / n - 3
        else:
            kurtosis = 0
        
        return DescriptiveStats(
            count=n,
            mean=mean,
            median=median,
            mode=mode,
            variance=variance,
            std_dev=std_dev,
            min_val=min_val,
            max_val=max_val,
            range_val=range_val,
            q1=q1,
            q3=q3,
            iqr=iqr,
            skewness=skewness,
            kurtosis=kurtosis
        )
    
    def _percentile(self, sorted_data: List[float], p: float) -> float:
        """Compute percentile"""
        n = len(sorted_data)
        k = (n - 1) * p / 100
        f = math.floor(k)
        c = math.ceil(k)
        if f == c:
            return sorted_data[int(k)]
        return sorted_data[int(f)] * (c - k) + sorted_data[int(c)] * (k - f)
    
    def create_distribution(
        self,
        dist_type: DistributionType,
        **params
    ) -> Distribution:
        """Create a probability distribution"""
        return Distribution(dist_type=dist_type, parameters=params)
    
    def normal_distribution(self, mean: float = 0, std: float = 1) -> Distribution:
        """Create normal distribution"""
        return Distribution(
            dist_type=DistributionType.NORMAL,
            parameters={'mean': mean, 'std': std}
        )
    
    def binomial_distribution(self, n: int, p: float) -> Distribution:
        """Create binomial distribution"""
        return Distribution(
            dist_type=DistributionType.BINOMIAL,
            parameters={'n': n, 'p': p}
        )
    
    def poisson_distribution(self, lam: float) -> Distribution:
        """Create Poisson distribution"""
        return Distribution(
            dist_type=DistributionType.POISSON,
            parameters={'lambda': lam}
        )
    
    def z_test(
        self,
        sample: List[float],
        population_mean: float,
        population_std: float,
        alpha: float = 0.05,
        alternative: str = "two-sided"
    ) -> HypothesisTest:
        """
        Perform z-test for population mean.
        
        Args:
            sample: Sample data
            population_mean: Hypothesized population mean
            population_std: Known population standard deviation
            alpha: Significance level
            alternative: 'two-sided', 'greater', or 'less'
        """
        n = len(sample)
        sample_mean = sum(sample) / n
        
        # Z statistic
        z = (sample_mean - population_mean) / (population_std / math.sqrt(n))
        
        # P-value (using normal approximation)
        if alternative == "two-sided":
            p_value = 2 * (1 - self._normal_cdf(abs(z)))
        elif alternative == "greater":
            p_value = 1 - self._normal_cdf(z)
        else:  # less
            p_value = self._normal_cdf(z)
        
        # Confidence interval
        z_crit = self._z_critical(alpha, alternative)
        margin = z_crit * population_std / math.sqrt(n)
        ci = (sample_mean - margin, sample_mean + margin)
        
        return HypothesisTest(
            test_type=TestType.Z_TEST,
            statistic=z,
            p_value=p_value,
            alpha=alpha,
            reject_null=p_value < alpha,
            null_hypothesis=f"μ = {population_mean}",
            alternative_hypothesis=f"μ ≠ {population_mean}" if alternative == "two-sided"
                                   else f"μ {'>' if alternative == 'greater' else '<'} {population_mean}",
            confidence_interval=ci
        )
    
    def t_test(
        self,
        sample: List[float],
        population_mean: float,
        alpha: float = 0.05,
        alternative: str = "two-sided"
    ) -> HypothesisTest:
        """
        Perform one-sample t-test.
        """
        n = len(sample)
        sample_mean = sum(sample) / n
        sample_std = math.sqrt(sum((x - sample_mean)**2 for x in sample) / (n - 1))
        
        # T statistic
        t = (sample_mean - population_mean) / (sample_std / math.sqrt(n))
        
        # P-value approximation (would need t-distribution table for exact)
        # Using normal approximation for large n
        if n >= 30:
            if alternative == "two-sided":
                p_value = 2 * (1 - self._normal_cdf(abs(t)))
            elif alternative == "greater":
                p_value = 1 - self._normal_cdf(t)
            else:
                p_value = self._normal_cdf(t)
        else:
            # Approximate
            p_value = 2 * (1 - self._normal_cdf(abs(t)))
        
        return HypothesisTest(
            test_type=TestType.T_TEST,
            statistic=t,
            p_value=p_value,
            alpha=alpha,
            reject_null=p_value < alpha,
            null_hypothesis=f"μ = {population_mean}",
            alternative_hypothesis=f"μ ≠ {population_mean}"
        )
    
    def _normal_cdf(self, x: float) -> float:
        """Standard normal CDF"""
        return 0.5 * (1 + math.erf(x / math.sqrt(2)))
    
    def _z_critical(self, alpha: float, alternative: str) -> float:
        """Get z critical value"""
        # Approximate inverse normal
        if alternative == "two-sided":
            alpha = alpha / 2
        
        # Common values
        z_values = {
            0.025: 1.96,
            0.05: 1.645,
            0.01: 2.326,
            0.005: 2.576
        }
        return z_values.get(alpha, 1.96)
    
    def linear_regression(
        self,
        x: List[float],
        y: List[float]
    ) -> Regression:
        """
        Perform simple linear regression.
        
        Args:
            x: Independent variable values
            y: Dependent variable values
            
        Returns:
            Regression result
        """
        n = len(x)
        if n != len(y):
            raise ValueError("x and y must have same length")
        
        # Means
        x_mean = sum(x) / n
        y_mean = sum(y) / n
        
        # Covariance and variance
        cov_xy = sum((x[i] - x_mean) * (y[i] - y_mean) for i in range(n)) / n
        var_x = sum((xi - x_mean) ** 2 for xi in x) / n
        
        # Coefficients
        if var_x == 0:
            slope = 0
        else:
            slope = cov_xy / var_x
        intercept = y_mean - slope * x_mean
        
        # Predictions and residuals
        predictions = [intercept + slope * xi for xi in x]
        residuals = [y[i] - predictions[i] for i in range(n)]
        
        # R-squared
        ss_res = sum(r ** 2 for r in residuals)
        ss_tot = sum((yi - y_mean) ** 2 for yi in y)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
        
        # Adjusted R-squared
        adjusted_r_squared = 1 - (1 - r_squared) * (n - 1) / (n - 2) if n > 2 else r_squared
        
        # Standard error
        std_error = math.sqrt(ss_res / (n - 2)) if n > 2 else 0
        
        return Regression(
            regression_type=RegressionType.LINEAR,
            coefficients=[slope],
            intercept=intercept,
            r_squared=r_squared,
            adjusted_r_squared=adjusted_r_squared,
            std_error=std_error,
            residuals=residuals
        )
    
    def correlation(
        self,
        x: List[float],
        y: List[float]
    ) -> Correlation:
        """
        Compute correlation between two variables.
        """
        n = len(x)
        if n != len(y):
            raise ValueError("x and y must have same length")
        
        # Pearson correlation
        x_mean = sum(x) / n
        y_mean = sum(y) / n
        
        numerator = sum((x[i] - x_mean) * (y[i] - y_mean) for i in range(n))
        denom_x = math.sqrt(sum((xi - x_mean) ** 2 for xi in x))
        denom_y = math.sqrt(sum((yi - y_mean) ** 2 for yi in y))
        
        if denom_x == 0 or denom_y == 0:
            pearson_r = 0
        else:
            pearson_r = numerator / (denom_x * denom_y)
        
        # Spearman rank correlation
        x_ranks = self._rank(x)
        y_ranks = self._rank(y)
        
        d_squared = sum((x_ranks[i] - y_ranks[i]) ** 2 for i in range(n))
        spearman_rho = 1 - (6 * d_squared) / (n * (n ** 2 - 1)) if n > 1 else 0
        
        # P-value for Pearson (t-test)
        if abs(pearson_r) < 1 and n > 2:
            t = pearson_r * math.sqrt((n - 2) / (1 - pearson_r ** 2))
            p_value = 2 * (1 - self._normal_cdf(abs(t)))  # Approximation
        else:
            p_value = 0 if abs(pearson_r) == 1 else 1
        
        # Interpretation
        abs_r = abs(pearson_r)
        if abs_r >= 0.9:
            interpretation = "Very strong"
        elif abs_r >= 0.7:
            interpretation = "Strong"
        elif abs_r >= 0.5:
            interpretation = "Moderate"
        elif abs_r >= 0.3:
            interpretation = "Weak"
        else:
            interpretation = "Very weak or no"
        
        interpretation += " positive" if pearson_r > 0 else " negative"
        interpretation += " correlation"
        
        return Correlation(
            pearson_r=pearson_r,
            spearman_rho=spearman_rho,
            p_value=p_value,
            interpretation=interpretation
        )
    
    def _rank(self, data: List[float]) -> List[float]:
        """Compute ranks for Spearman correlation"""
        sorted_indices = sorted(range(len(data)), key=lambda i: data[i])
        ranks = [0.0] * len(data)
        for rank, idx in enumerate(sorted_indices, 1):
            ranks[idx] = float(rank)
        return ranks
    
    def chi_square_test(
        self,
        observed: List[int],
        expected: List[float],
        alpha: float = 0.05
    ) -> HypothesisTest:
        """
        Perform chi-square goodness of fit test.
        """
        if len(observed) != len(expected):
            raise ValueError("Observed and expected must have same length")
        
        # Chi-square statistic
        chi2 = sum((o - e) ** 2 / e for o, e in zip(observed, expected) if e > 0)
        
        # Degrees of freedom
        df = len(observed) - 1
        
        # P-value approximation (would need chi-square table for exact)
        # Using normal approximation for large df
        if df >= 30:
            z = (chi2 - df) / math.sqrt(2 * df)
            p_value = 1 - self._normal_cdf(z)
        else:
            # Very rough approximation
            p_value = 1 - self._normal_cdf((chi2 - df) / math.sqrt(2 * df))
        
        return HypothesisTest(
            test_type=TestType.CHI_SQUARE,
            statistic=chi2,
            p_value=max(0, min(1, p_value)),
            alpha=alpha,
            reject_null=p_value < alpha,
            null_hypothesis="Observed frequencies match expected",
            alternative_hypothesis="Observed frequencies differ from expected"
        )
    
    def bayesian_update(
        self,
        prior: Distribution,
        likelihood_mean: float,
        likelihood_std: float,
        data_mean: float,
        n_observations: int
    ) -> BayesianInference:
        """
        Perform Bayesian inference for normal prior and likelihood.
        
        Conjugate prior update for normal-normal model.
        """
        # Prior parameters
        prior_mean = prior.parameters.get('mean', 0)
        prior_std = prior.parameters.get('std', 1)
        prior_var = prior_std ** 2
        
        # Likelihood variance per observation
        data_var = likelihood_std ** 2 / n_observations
        
        # Posterior (normal-normal conjugate)
        post_var = 1 / (1/prior_var + 1/data_var)
        post_mean = post_var * (prior_mean/prior_var + data_mean/data_var)
        post_std = math.sqrt(post_var)
        
        posterior = Distribution(
            dist_type=DistributionType.NORMAL,
            parameters={'mean': post_mean, 'std': post_std}
        )
        
        # 95% credible interval
        z = 1.96
        ci = (post_mean - z * post_std, post_mean + z * post_std)
        
        return BayesianInference(
            prior=prior,
            likelihood=f"N({likelihood_mean}, {likelihood_std}²)",
            posterior=posterior,
            credible_interval=ci,
            map_estimate=post_mean  # For normal, MAP = mean
        )
    
    def bootstrap_confidence_interval(
        self,
        data: List[float],
        statistic: Callable[[List[float]], float],
        confidence: float = 0.95,
        n_bootstrap: int = 1000
    ) -> Tuple[float, float]:
        """
        Compute bootstrap confidence interval.
        
        Args:
            data: Original data
            statistic: Function to compute statistic of interest
            confidence: Confidence level
            n_bootstrap: Number of bootstrap samples
        """
        bootstrap_stats = []
        n = len(data)
        
        for _ in range(n_bootstrap):
            sample = [random.choice(data) for _ in range(n)]
            bootstrap_stats.append(statistic(sample))
        
        bootstrap_stats.sort()
        
        alpha = 1 - confidence
        lower_idx = int(alpha / 2 * n_bootstrap)
        upper_idx = int((1 - alpha / 2) * n_bootstrap)
        
        return (bootstrap_stats[lower_idx], bootstrap_stats[upper_idx])
