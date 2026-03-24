/*
  ==============================================================================
    Performance Profiling and Benchmarking Knowledge Base
    
    Comprehensive guide to profiling, monitoring, and benchmarking audio DSP
    performance in JUCE applications. Includes high-resolution timing, real-time
    monitoring, statistical analysis, and optimization validation techniques.
    
    Topics covered:
    1. Profiling Tools and Instrumentation
    2. Real-Time Performance Monitoring
    3. Benchmarking Frameworks
    4. Optimization Validation
    
    Target: 650 lines of production-quality C++ code
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>
#include <chrono>
#include <vector>
#include <algorithm>
#include <numeric>
#include <atomic>
#include <fstream>

/*
  ==============================================================================
    SECTION 1: PROFILING TOOLS AND INSTRUMENTATION (160 lines)
    
    High-precision timing, scope-based profilers, CPU cycle counting,
    memory tracking, and call stack profiling for detailed performance analysis.
  ==============================================================================
*/

// High-resolution timer for precise timing measurements
class HighResolutionTimer
{
public:
    using Clock = std::chrono::high_resolution_clock;
    using TimePoint = std::chrono::time_point<Clock>;
    using Duration = std::chrono::nanoseconds;
    
    HighResolutionTimer() : startTime(Clock::now()) {}
    
    void start()
    {
        startTime = Clock::now();
    }
    
    double getElapsedMilliseconds() const
    {
        auto now = Clock::now();
        auto duration = std::chrono::duration_cast<std::chrono::nanoseconds>(now - startTime);
        return duration.count() / 1000000.0;
    }
    
    double getElapsedMicroseconds() const
    {
        auto now = Clock::now();
        auto duration = std::chrono::duration_cast<std::chrono::nanoseconds>(now - startTime);
        return duration.count() / 1000.0;
    }
    
    int64_t getElapsedNanoseconds() const
    {
        auto now = Clock::now();
        return std::chrono::duration_cast<std::chrono::nanoseconds>(now - startTime).count();
    }
    
private:
    TimePoint startTime;
};

// RAII-based scope profiler that automatically logs timing on destruction
class ScopeProfiler
{
public:
    ScopeProfiler(const juce::String& scopeName, double thresholdMs = 0.0)
        : name(scopeName), threshold(thresholdMs)
    {
        timer.start();
    }
    
    ~ScopeProfiler()
    {
        double elapsed = timer.getElapsedMilliseconds();
        if (elapsed >= threshold)
        {
            juce::Logger::writeToLog(name + ": " + juce::String(elapsed, 3) + " ms");
        }
    }
    
    // Get elapsed time without destroying the profiler
    double getElapsed() const
    {
        return timer.getElapsedMilliseconds();
    }
    
private:
    juce::String name;
    double threshold;
    HighResolutionTimer timer;
    
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(ScopeProfiler)
};

// CPU cycle counter for ultra-precise measurements (x86/x64 only)
class CPUCycleCounter
{
public:
    CPUCycleCounter()
    {
        #if JUCE_INTEL
        startCycles = readTSC();
        #endif
    }
    
    void start()
    {
        #if JUCE_INTEL
        startCycles = readTSC();
        #endif
    }
    
    uint64_t getElapsedCycles() const
    {
        #if JUCE_INTEL
        return readTSC() - startCycles;
        #else
        return 0;
        #endif
    }
    
    double getCyclesPerSecond() const
    {
        // Typical modern CPUs: 2-4 GHz
        return 3.0e9; // 3 GHz baseline
    }
    
private:
    uint64_t startCycles = 0;
    
    #if JUCE_INTEL
    static inline uint64_t readTSC()
    {
        #if JUCE_MSVC
        return __rdtsc();
        #elif JUCE_GCC || JUCE_CLANG
        uint32_t lo, hi;
        __asm__ __volatile__ ("rdtsc" : "=a"(lo), "=d"(hi));
        return ((uint64_t)hi << 32) | lo;
        #else
        return 0;
        #endif
    }
    #endif
};

// Memory allocation tracker for detecting heap allocations
class MemoryAllocationTracker
{
public:
    struct AllocationInfo
    {
        size_t size;
        void* address;
        juce::String callsite;
        juce::Time timestamp;
    };
    
    static MemoryAllocationTracker& getInstance()
    {
        static MemoryAllocationTracker instance;
        return instance;
    }
    
    void trackAllocation(void* ptr, size_t size, const juce::String& callsite = {})
    {
        if (!enabled) return;
        
        juce::ScopedLock lock(mutex);
        allocations.push_back({size, ptr, callsite, juce::Time::getCurrentTime()});
        totalAllocated.fetch_add(size);
        allocationCount.fetch_add(1);
    }
    
    void trackDeallocation(void* ptr)
    {
        if (!enabled) return;
        
        juce::ScopedLock lock(mutex);
        for (auto it = allocations.begin(); it != allocations.end(); ++it)
        {
            if (it->address == ptr)
            {
                totalDeallocated.fetch_add(it->size);
                allocations.erase(it);
                break;
            }
        }
    }
    
    void reset()
    {
        juce::ScopedLock lock(mutex);
        allocations.clear();
        totalAllocated = 0;
        totalDeallocated = 0;
        allocationCount = 0;
    }
    
    size_t getTotalAllocated() const { return totalAllocated.load(); }
    size_t getTotalDeallocated() const { return totalDeallocated.load(); }
    size_t getAllocationCount() const { return allocationCount.load(); }
    size_t getLeakedBytes() const { return totalAllocated.load() - totalDeallocated.load(); }
    
    void setEnabled(bool shouldBeEnabled) { enabled = shouldBeEnabled; }
    
private:
    MemoryAllocationTracker() = default;
    
    std::vector<AllocationInfo> allocations;
    std::atomic<size_t> totalAllocated{0};
    std::atomic<size_t> totalDeallocated{0};
    std::atomic<size_t> allocationCount{0};
    bool enabled = false;
    juce::CriticalSection mutex;
};

/*
  ==============================================================================
    SECTION 2: REAL-TIME PERFORMANCE MONITORING (160 lines)
    
    DSP load meters, buffer underrun detection, latency measurements,
    thread contention monitoring, and performance statistics collection.
  ==============================================================================
*/

// DSP load meter for tracking CPU usage in audio callback
class DSPLoadMeter
{
public:
    DSPLoadMeter() = default;
    
    void setBufferSize(int bufferSize)
    {
        expectedBufferSize = bufferSize;
    }
    
    void setSampleRate(double sampleRate)
    {
        expectedSampleRate = sampleRate;
        if (expectedBufferSize > 0)
        {
            expectedDurationMs = (expectedBufferSize / sampleRate) * 1000.0;
        }
    }
    
    void startMeasurement()
    {
        timer.start();
    }
    
    void endMeasurement()
    {
        double actualDurationMs = timer.getElapsedMilliseconds();
        
        // Calculate load as percentage of available time
        double load = (actualDurationMs / expectedDurationMs) * 100.0;
        
        // Update statistics
        updateStats(load, actualDurationMs);
    }
    
    double getCurrentLoad() const { return currentLoad.load(); }
    double getAverageLoad() const { return averageLoad.load(); }
    double getPeakLoad() const { return peakLoad.load(); }
    double getMinLoad() const { return minLoad.load(); }
    
    void reset()
    {
        currentLoad = 0.0;
        averageLoad = 0.0;
        peakLoad = 0.0;
        minLoad = 100.0;
        sampleCount = 0;
    }
    
private:
    void updateStats(double load, double duration)
    {
        currentLoad = load;
        
        // Update peak
        double currentPeak = peakLoad.load();
        while (load > currentPeak && !peakLoad.compare_exchange_weak(currentPeak, load));
        
        // Update minimum
        double currentMin = minLoad.load();
        while (load < currentMin && !minLoad.compare_exchange_weak(currentMin, load));
        
        // Update average (exponential moving average)
        const double alpha = 0.1; // Smoothing factor
        double currentAvg = averageLoad.load();
        averageLoad = currentAvg * (1.0 - alpha) + load * alpha;
        
        sampleCount++;
    }
    
    HighResolutionTimer timer;
    int expectedBufferSize = 512;
    double expectedSampleRate = 48000.0;
    double expectedDurationMs = 10.67; // 512 samples at 48kHz
    
    std::atomic<double> currentLoad{0.0};
    std::atomic<double> averageLoad{0.0};
    std::atomic<double> peakLoad{0.0};
    std::atomic<double> minLoad{100.0};
    std::atomic<int> sampleCount{0};
};

// Buffer underrun detector
class BufferUnderrunDetector
{
public:
    struct UnderrunEvent
    {
        juce::Time timestamp;
        double loadAtUnderrun;
        int consecutiveUnderruns;
    };
    
    void checkForUnderrun(double currentLoad, double threshold = 95.0)
    {
        if (currentLoad >= threshold)
        {
            consecutiveUnderruns++;
            underrunCount++;
            
            if (consecutiveUnderruns >= consecutiveThreshold)
            {
                reportUnderrun(currentLoad);
            }
        }
        else
        {
            consecutiveUnderruns = 0;
        }
    }
    
    int getUnderrunCount() const { return underrunCount.load(); }
    
    const std::vector<UnderrunEvent>& getUnderrunHistory() const
    {
        return underrunHistory;
    }
    
    void reset()
    {
        underrunCount = 0;
        consecutiveUnderruns = 0;
        underrunHistory.clear();
    }
    
private:
    void reportUnderrun(double load)
    {
        UnderrunEvent event;
        event.timestamp = juce::Time::getCurrentTime();
        event.loadAtUnderrun = load;
        event.consecutiveUnderruns = consecutiveUnderruns;
        
        underrunHistory.push_back(event);
        
        juce::Logger::writeToLog("UNDERRUN DETECTED: Load = " + 
                                juce::String(load, 1) + "%, Consecutive = " +
                                juce::String(consecutiveUnderruns));
    }
    
    std::atomic<int> underrunCount{0};
    int consecutiveUnderruns = 0;
    int consecutiveThreshold = 3; // Report after 3 consecutive overloads
    std::vector<UnderrunEvent> underrunHistory;
};

// Latency measurement system
class LatencyMeasurement
{
public:
    struct LatencyStats
    {
        double averageMs = 0.0;
        double minMs = 0.0;
        double maxMs = 0.0;
        double jitterMs = 0.0; // Standard deviation
        int sampleCount = 0;
    };
    
    void recordLatency(double latencyMs)
    {
        latencies.push_back(latencyMs);
        
        // Keep only recent samples
        if (latencies.size() > maxSamples)
        {
            latencies.erase(latencies.begin());
        }
    }
    
    LatencyStats calculateStats() const
    {
        LatencyStats stats;
        
        if (latencies.empty())
            return stats;
        
        stats.sampleCount = static_cast<int>(latencies.size());
        
        // Calculate average
        double sum = std::accumulate(latencies.begin(), latencies.end(), 0.0);
        stats.averageMs = sum / latencies.size();
        
        // Find min and max
        stats.minMs = *std::min_element(latencies.begin(), latencies.end());
        stats.maxMs = *std::max_element(latencies.begin(), latencies.end());
        
        // Calculate jitter (standard deviation)
        double variance = 0.0;
        for (double latency : latencies)
        {
            double diff = latency - stats.averageMs;
            variance += diff * diff;
        }
        stats.jitterMs = std::sqrt(variance / latencies.size());
        
        return stats;
    }
    
    void reset()
    {
        latencies.clear();
    }
    
private:
    std::vector<double> latencies;
    const size_t maxSamples = 1000;
};

// Thread contention monitor
class ThreadContentionMonitor
{
public:
    void recordLockWait(const juce::String& lockName, double waitTimeMs)
    {
        juce::ScopedLock lock(mutex);
        
        auto& info = lockInfo[lockName];
        info.totalWaitTime += waitTimeMs;
        info.waitCount++;
        info.maxWaitTime = juce::jmax(info.maxWaitTime, waitTimeMs);
        
        if (waitTimeMs > warningThreshold)
        {
            juce::Logger::writeToLog("Thread contention warning on " + lockName + 
                                    ": " + juce::String(waitTimeMs, 2) + " ms");
        }
    }
    
    struct LockStatistics
    {
        double totalWaitTime = 0.0;
        double maxWaitTime = 0.0;
        int waitCount = 0;
        
        double getAverageWaitTime() const
        {
            return waitCount > 0 ? totalWaitTime / waitCount : 0.0;
        }
    };
    
    std::map<juce::String, LockStatistics> getLockStatistics() const
    {
        juce::ScopedLock lock(mutex);
        return lockInfo;
    }
    
    void setWarningThreshold(double thresholdMs)
    {
        warningThreshold = thresholdMs;
    }
    
    void reset()
    {
        juce::ScopedLock lock(mutex);
        lockInfo.clear();
    }
    
private:
    std::map<juce::String, LockStatistics> lockInfo;
    double warningThreshold = 1.0; // Warn if lock wait exceeds 1ms
    mutable juce::CriticalSection mutex;
};

/*
  ==============================================================================
    SECTION 3: BENCHMARKING FRAMEWORKS (165 lines)
    
    Audio algorithm benchmarks, comparative performance tests, statistical
    analysis, regression testing, and automated benchmark suites.
  ==============================================================================
*/

// Benchmark result container
struct BenchmarkResult
{
    juce::String name;
    double averageMs = 0.0;
    double minMs = 0.0;
    double maxMs = 0.0;
    double medianMs = 0.0;
    double standardDeviation = 0.0;
    double percentile95Ms = 0.0;
    double percentile99Ms = 0.0;
    int iterations = 0;
    juce::Time timestamp;
};

// Core benchmarking framework
class BenchmarkFramework
{
public:
    using BenchmarkFunction = std::function<void()>;
    
    BenchmarkFramework()
    {
        warmupIterations = 10;
        measurementIterations = 100;
    }
    
    BenchmarkResult runBenchmark(const juce::String& name, BenchmarkFunction func)
    {
        // Warmup phase
        for (int i = 0; i < warmupIterations; ++i)
        {
            func();
        }
        
        // Measurement phase
        std::vector<double> timings;
        timings.reserve(measurementIterations);
        
        HighResolutionTimer timer;
        
        for (int i = 0; i < measurementIterations; ++i)
        {
            timer.start();
            func();
            timings.push_back(timer.getElapsedMilliseconds());
        }
        
        // Analyze results
        return analyzeTimings(name, timings);
    }
    
    void setWarmupIterations(int iterations) { warmupIterations = iterations; }
    void setMeasurementIterations(int iterations) { measurementIterations = iterations; }
    
private:
    BenchmarkResult analyzeTimings(const juce::String& name, std::vector<double>& timings)
    {
        BenchmarkResult result;
        result.name = name;
        result.iterations = static_cast<int>(timings.size());
        result.timestamp = juce::Time::getCurrentTime();
        
        if (timings.empty())
            return result;
        
        // Sort for percentile calculations
        std::sort(timings.begin(), timings.end());
        
        // Average
        double sum = std::accumulate(timings.begin(), timings.end(), 0.0);
        result.averageMs = sum / timings.size();
        
        // Min and max
        result.minMs = timings.front();
        result.maxMs = timings.back();
        
        // Median
        size_t mid = timings.size() / 2;
        result.medianMs = timings.size() % 2 == 0 
            ? (timings[mid - 1] + timings[mid]) / 2.0 
            : timings[mid];
        
        // Standard deviation
        double variance = 0.0;
        for (double timing : timings)
        {
            double diff = timing - result.averageMs;
            variance += diff * diff;
        }
        result.standardDeviation = std::sqrt(variance / timings.size());
        
        // Percentiles
        result.percentile95Ms = timings[static_cast<size_t>(timings.size() * 0.95)];
        result.percentile99Ms = timings[static_cast<size_t>(timings.size() * 0.99)];
        
        return result;
    }
    
    int warmupIterations;
    int measurementIterations;
};

// Audio algorithm benchmark suite
class AudioAlgorithmBenchmarks
{
public:
    struct AudioTestConfig
    {
        int sampleRate = 48000;
        int bufferSize = 512;
        int numChannels = 2;
        int durationSeconds = 5;
    };
    
    static BenchmarkResult benchmarkFilterProcessing(const AudioTestConfig& config)
    {
        // Setup test audio buffer
        juce::AudioBuffer<float> buffer(config.numChannels, config.bufferSize);
        buffer.clear();
        
        // Create filter
        juce::IIRFilter filter;
        filter.setCoefficients(juce::IIRCoefficients::makeLowPass(
            config.sampleRate, 1000.0, 0.707));
        
        BenchmarkFramework framework;
        framework.setMeasurementIterations(1000);
        
        return framework.runBenchmark("IIR Filter Processing", [&]()
        {
            for (int channel = 0; channel < config.numChannels; ++channel)
            {
                filter.processSamples(buffer.getWritePointer(channel), 
                                     config.bufferSize);
            }
        });
    }
    
    static BenchmarkResult benchmarkFFT(int fftSize)
    {
        juce::dsp::FFT fft(static_cast<int>(std::log2(fftSize)));
        std::vector<float> data(fftSize * 2, 0.0f);
        
        // Fill with test signal
        for (int i = 0; i < fftSize; ++i)
        {
            data[i] = std::sin(2.0f * juce::MathConstants<float>::pi * i / fftSize);
        }
        
        BenchmarkFramework framework;
        framework.setMeasurementIterations(500);
        
        return framework.runBenchmark("FFT " + juce::String(fftSize), [&]()
        {
            fft.performFrequencyOnlyForwardTransform(data.data());
        });
    }
    
    static BenchmarkResult benchmarkConvolution(int kernelSize, int bufferSize)
    {
        std::vector<float> input(bufferSize, 0.0f);
        std::vector<float> kernel(kernelSize, 1.0f / kernelSize);
        std::vector<float> output(bufferSize, 0.0f);
        
        // Fill input with test signal
        for (int i = 0; i < bufferSize; ++i)
        {
            input[i] = std::sin(2.0f * juce::MathConstants<float>::pi * i / 100.0f);
        }
        
        BenchmarkFramework framework;
        
        return framework.runBenchmark(
            "Convolution (kernel=" + juce::String(kernelSize) + ")", [&]()
        {
            for (int i = 0; i < bufferSize; ++i)
            {
                float sum = 0.0f;
                for (int k = 0; k < kernelSize && i - k >= 0; ++k)
                {
                    sum += input[i - k] * kernel[k];
                }
                output[i] = sum;
            }
        });
    }
};

// Comparative performance test framework
class ComparativeBenchmark
{
public:
    struct Comparison
    {
        BenchmarkResult baseline;
        BenchmarkResult optimized;
        double speedupFactor = 0.0;
        double improvementPercent = 0.0;
        bool isImprovement = false;
    };
    
    static Comparison compareImplementations(
        const juce::String& testName,
        std::function<void()> baselineFunc,
        std::function<void()> optimizedFunc)
    {
        BenchmarkFramework framework;
        
        Comparison comp;
        comp.baseline = framework.runBenchmark(testName + " (Baseline)", baselineFunc);
        comp.optimized = framework.runBenchmark(testName + " (Optimized)", optimizedFunc);
        
        // Calculate speedup
        if (comp.optimized.averageMs > 0.0)
        {
            comp.speedupFactor = comp.baseline.averageMs / comp.optimized.averageMs;
            comp.improvementPercent = ((comp.baseline.averageMs - comp.optimized.averageMs) 
                                      / comp.baseline.averageMs) * 100.0;
            comp.isImprovement = comp.speedupFactor > 1.0;
        }
        
        return comp;
    }
    
    static juce::String formatComparison(const Comparison& comp)
    {
        juce::String report;
        report << "Baseline: " << juce::String(comp.baseline.averageMs, 3) << " ms\n";
        report << "Optimized: " << juce::String(comp.optimized.averageMs, 3) << " ms\n";
        report << "Speedup: " << juce::String(comp.speedupFactor, 2) << "x\n";
        report << "Improvement: " << juce::String(comp.improvementPercent, 1) << "%\n";
        report << "Status: " << (comp.isImprovement ? "IMPROVED" : "REGRESSION");
        return report;
    }
};

// Automated benchmark suite with regression detection
class BenchmarkSuite
{
public:
    void addBenchmark(const juce::String& name, std::function<void()> func)
    {
        benchmarks[name] = func;
    }
    
    std::map<juce::String, BenchmarkResult> runAll()
    {
        BenchmarkFramework framework;
        std::map<juce::String, BenchmarkResult> results;
        
        for (const auto& [name, func] : benchmarks)
        {
            results[name] = framework.runBenchmark(name, func);
        }
        
        return results;
    }
    
    bool checkForRegressions(
        const std::map<juce::String, BenchmarkResult>& baseline,
        const std::map<juce::String, BenchmarkResult>& current,
        double regressionThreshold = 0.10) // 10% slower is a regression
    {
        bool hasRegression = false;
        
        for (const auto& [name, currentResult] : current)
        {
            auto it = baseline.find(name);
            if (it != baseline.end())
            {
                const auto& baselineResult = it->second;
                double change = (currentResult.averageMs - baselineResult.averageMs) 
                              / baselineResult.averageMs;
                
                if (change > regressionThreshold)
                {
                    juce::Logger::writeToLog(
                        "REGRESSION DETECTED: " + name + 
                        " is " + juce::String(change * 100.0, 1) + "% slower");
                    hasRegression = true;
                }
            }
        }
        
        return hasRegression;
    }
    
private:
    std::map<juce::String, std::function<void()>> benchmarks;
};

/*
  ==============================================================================
    SECTION 4: OPTIMIZATION VALIDATION (165 lines)
    
    Before/after comparisons, SIMD effectiveness verification, cache performance
    analysis, memory bandwidth measurement, and branch prediction efficiency.
  ==============================================================================
*/

// Optimization validation framework
class OptimizationValidator
{
public:
    struct ValidationResult
    {
        juce::String optimizationName;
        double baselineTimeMs = 0.0;
        double optimizedTimeMs = 0.0;
        double speedup = 0.0;
        bool meetsTarget = false;
        juce::String notes;
    };
    
    static ValidationResult validateOptimization(
        const juce::String& name,
        std::function<void()> baseline,
        std::function<void()> optimized,
        double targetSpeedup = 1.5)
    {
        auto comparison = ComparativeBenchmark::compareImplementations(
            name, baseline, optimized);
        
        ValidationResult result;
        result.optimizationName = name;
        result.baselineTimeMs = comparison.baseline.averageMs;
        result.optimizedTimeMs = comparison.optimized.averageMs;
        result.speedup = comparison.speedupFactor;
        result.meetsTarget = comparison.speedupFactor >= targetSpeedup;
        
        if (result.meetsTarget)
        {
            result.notes = "Optimization successful: " + 
                          juce::String(comparison.speedupFactor, 2) + "x speedup";
        }
        else
        {
            result.notes = "Optimization below target: " + 
                          juce::String(comparison.speedupFactor, 2) + "x (target: " +
                          juce::String(targetSpeedup, 1) + "x)";
        }
        
        return result;
    }
};

// SIMD vectorization effectiveness analyzer
class SIMDEffectivenessAnalyzer
{
public:
    struct SIMDAnalysis
    {
        double scalarTimeMs = 0.0;
        double simdTimeMs = 0.0;
        double theoreticalSpeedup = 0.0; // Based on vector width
        double actualSpeedup = 0.0;
        double efficiency = 0.0; // actual / theoretical
        int vectorWidth = 0;
    };
    
    static SIMDAnalysis analyzeVectorization(
        std::function<void(float*, int)> scalarFunc,
        std::function<void(float*, int)> simdFunc,
        int bufferSize = 1024)
    {
        std::vector<float> data(bufferSize);
        BenchmarkFramework framework;
        framework.setMeasurementIterations(1000);
        
        SIMDAnalysis analysis;
        
        // Benchmark scalar version
        auto scalarResult = framework.runBenchmark("Scalar", [&]()
        {
            scalarFunc(data.data(), bufferSize);
        });
        analysis.scalarTimeMs = scalarResult.averageMs;
        
        // Benchmark SIMD version
        auto simdResult = framework.runBenchmark("SIMD", [&]()
        {
            simdFunc(data.data(), bufferSize);
        });
        analysis.simdTimeMs = simdResult.averageMs;
        
        // Determine vector width
        #if JUCE_USE_AVX
        analysis.vectorWidth = 8; // AVX processes 8 floats at once
        #elif JUCE_USE_SSE
        analysis.vectorWidth = 4; // SSE processes 4 floats at once
        #elif JUCE_USE_ARM_NEON
        analysis.vectorWidth = 4; // NEON processes 4 floats at once
        #else
        analysis.vectorWidth = 1;
        #endif
        
        // Calculate metrics
        analysis.theoreticalSpeedup = static_cast<double>(analysis.vectorWidth);
        analysis.actualSpeedup = analysis.scalarTimeMs / analysis.simdTimeMs;
        analysis.efficiency = (analysis.actualSpeedup / analysis.theoreticalSpeedup) * 100.0;
        
        return analysis;
    }
    
    static juce::String formatAnalysis(const SIMDAnalysis& analysis)
    {
        juce::String report;
        report << "Vector Width: " << analysis.vectorWidth << "\n";
        report << "Scalar Time: " << juce::String(analysis.scalarTimeMs, 3) << " ms\n";
        report << "SIMD Time: " << juce::String(analysis.simdTimeMs, 3) << " ms\n";
        report << "Theoretical Speedup: " << juce::String(analysis.theoreticalSpeedup, 1) << "x\n";
        report << "Actual Speedup: " << juce::String(analysis.actualSpeedup, 2) << "x\n";
        report << "Efficiency: " << juce::String(analysis.efficiency, 1) << "%";
        return report;
    }
};

// Cache performance analyzer
class CachePerformanceAnalyzer
{
public:
    struct CacheMetrics
    {
        double sequentialAccessTimeMs = 0.0;
        double randomAccessTimeMs = 0.0;
        double cacheEfficiency = 0.0;
        size_t dataSize = 0;
    };
    
    static CacheMetrics analyzeCachePerformance(size_t dataSize)
    {
        std::vector<float> data(dataSize);
        std::vector<int> indices(dataSize);
        
        // Fill with test data
        for (size_t i = 0; i < dataSize; ++i)
        {
            data[i] = static_cast<float>(i);
            indices[i] = static_cast<int>(i);
        }
        
        // Shuffle indices for random access
        std::random_device rd;
        std::mt19937 gen(rd());
        std::shuffle(indices.begin(), indices.end(), gen);
        
        BenchmarkFramework framework;
        framework.setMeasurementIterations(100);
        
        CacheMetrics metrics;
        metrics.dataSize = dataSize;
        
        // Benchmark sequential access
        auto seqResult = framework.runBenchmark("Sequential Access", [&]()
        {
            float sum = 0.0f;
            for (size_t i = 0; i < dataSize; ++i)
            {
                sum += data[i];
            }
            // Prevent optimization
            juce::ignoreUnused(sum);
        });
        metrics.sequentialAccessTimeMs = seqResult.averageMs;
        
        // Benchmark random access
        auto randResult = framework.runBenchmark("Random Access", [&]()
        {
            float sum = 0.0f;
            for (size_t i = 0; i < dataSize; ++i)
            {
                sum += data[indices[i]];
            }
            juce::ignoreUnused(sum);
        });
        metrics.randomAccessTimeMs = randResult.averageMs;
        
        // Calculate cache efficiency (lower ratio = better cache utilization)
        metrics.cacheEfficiency = metrics.sequentialAccessTimeMs / 
                                 metrics.randomAccessTimeMs;
        
        return metrics;
    }
};

// Memory bandwidth measurement
class MemoryBandwidthMeasurement
{
public:
    struct BandwidthResult
    {
        double throughputGBps = 0.0;
        double timeMs = 0.0;
        size_t dataSize = 0;
        juce::String operationType;
    };
    
    static BandwidthResult measureCopyBandwidth(size_t dataSize)
    {
        std::vector<float> source(dataSize);
        std::vector<float> dest(dataSize);
        
        // Fill source with test data
        for (size_t i = 0; i < dataSize; ++i)
        {
            source[i] = static_cast<float>(i);
        }
        
        HighResolutionTimer timer;
        timer.start();
        
        std::memcpy(dest.data(), source.data(), dataSize * sizeof(float));
        
        double timeMs = timer.getElapsedMilliseconds();
        
        BandwidthResult result;
        result.dataSize = dataSize * sizeof(float);
        result.timeMs = timeMs;
        result.throughputGBps = (result.dataSize / 1e9) / (timeMs / 1000.0);
        result.operationType = "memcpy";
        
        return result;
    }
    
    static BandwidthResult measureStreamingBandwidth(size_t dataSize)
    {
        std::vector<float> data(dataSize);
        
        HighResolutionTimer timer;
        timer.start();
        
        // Streaming write operation
        for (size_t i = 0; i < dataSize; ++i)
        {
            data[i] = static_cast<float>(i) * 0.5f;
        }
        
        double timeMs = timer.getElapsedMilliseconds();
        
        BandwidthResult result;
        result.dataSize = dataSize * sizeof(float);
        result.timeMs = timeMs;
        result.throughputGBps = (result.dataSize / 1e9) / (timeMs / 1000.0);
        result.operationType = "streaming";
        
        return result;
    }
};

// Branch prediction efficiency analyzer
class BranchPredictionAnalyzer
{
public:
    struct BranchMetrics
    {
        double predictableTimeMs = 0.0;
        double unpredictableTimeMs = 0.0;
        double branchPenalty = 0.0; // Percentage overhead from misprediction
    };
    
    static BranchMetrics analyzeBranchPrediction(int iterations = 100000)
    {
        std::vector<int> predictableData(iterations);
        std::vector<int> unpredictableData(iterations);
        
        // Predictable pattern (sorted)
        for (int i = 0; i < iterations; ++i)
        {
            predictableData[i] = i % 100;
        }
        std::sort(predictableData.begin(), predictableData.end());
        
        // Unpredictable pattern (random)
        std::random_device rd;
        std::mt19937 gen(rd());
        for (int i = 0; i < iterations; ++i)
        {
            unpredictableData[i] = gen() % 100;
        }
        
        BenchmarkFramework framework;
        framework.setMeasurementIterations(100);
        
        BranchMetrics metrics;
        
        // Benchmark predictable branches
        auto predResult = framework.runBenchmark("Predictable Branches", [&]()
        {
            int sum = 0;
            for (int i = 0; i < iterations; ++i)
            {
                if (predictableData[i] < 50)
                    sum += predictableData[i];
                else
                    sum -= predictableData[i];
            }
            juce::ignoreUnused(sum);
        });
        metrics.predictableTimeMs = predResult.averageMs;
        
        // Benchmark unpredictable branches
        auto unpredResult = framework.runBenchmark("Unpredictable Branches", [&]()
        {
            int sum = 0;
            for (int i = 0; i < iterations; ++i)
            {
                if (unpredictableData[i] < 50)
                    sum += unpredictableData[i];
                else
                    sum -= unpredictableData[i];
            }
            juce::ignoreUnused(sum);
        });
        metrics.unpredictableTimeMs = unpredResult.averageMs;
        
        // Calculate branch misprediction penalty
        metrics.branchPenalty = ((metrics.unpredictableTimeMs - metrics.predictableTimeMs) 
                                / metrics.predictableTimeMs) * 100.0;
        
        return metrics;
    }
    
    static juce::String formatMetrics(const BranchMetrics& metrics)
    {
        juce::String report;
        report << "Predictable Branches: " << juce::String(metrics.predictableTimeMs, 3) << " ms\n";
        report << "Unpredictable Branches: " << juce::String(metrics.unpredictableTimeMs, 3) << " ms\n";
        report << "Misprediction Penalty: " << juce::String(metrics.branchPenalty, 1) << "%";
        return report;
    }
};

/*
  ==============================================================================
    USAGE EXAMPLE: Complete Profiling and Benchmarking Workflow
  ==============================================================================

void demonstrateProfilingAndBenchmarking()
{
    // 1. Profile a specific operation
    {
        ScopeProfiler profiler("Audio Processing", 5.0); // Warn if > 5ms
        // ... perform audio processing ...
    }
    
    // 2. Monitor DSP load
    DSPLoadMeter loadMeter;
    loadMeter.setSampleRate(48000.0);
    loadMeter.setBufferSize(512);
    
    loadMeter.startMeasurement();
    // ... audio callback processing ...
    loadMeter.endMeasurement();
    
    DBG("CPU Load: " + juce::String(loadMeter.getCurrentLoad(), 1) + "%");
    
    // 3. Run benchmarks
    auto fftResult = AudioAlgorithmBenchmarks::benchmarkFFT(2048);
    DBG("FFT 2048: " + juce::String(fftResult.averageMs, 3) + " ms");
    
    // 4. Compare implementations
    auto comparison = ComparativeBenchmark::compareImplementations(
        "Buffer Processing",
        []() { /* baseline implementation */ },
        []() { /* optimized implementation */ }
    );
    
    DBG(ComparativeBenchmark::formatComparison(comparison));
    
    // 5. Validate SIMD optimization
    auto simdAnalysis = SIMDEffectivenessAnalyzer::analyzeVectorization(
        [](float* data, int size) { /* scalar code */ },
        [](float* data, int size) { /* SIMD code */ }
    );
    
    DBG(SIMDEffectivenessAnalyzer::formatAnalysis(simdAnalysis));
}

*/
