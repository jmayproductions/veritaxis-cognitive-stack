<script>
  /**
   * DOE Analysis Component - Veritaxis Frontend
   * SvelteKit component for running DOE analyses
   */
  
  import { onMount } from 'svelte';
  
  // Component state
  let query = '';
  let mode = 'standard';
  let loading = false;
  let result = null;
  let error = null;
  
  // Analysis settings
  let showAdvanced = false;
  let riskThreshold = 0.15;
  let maxModules = 20;
  let startDate = '2015-01-01';
  let endDate = '2025-12-31';
  
  /**
   * Run DOE analysis
   */
  async function runAnalysis() {
    if (!query.trim()) {
      error = 'Please enter a query';
      return;
    }
    
    loading = true;
    error = null;
    result = null;
    
    try {
      const requestBody = {
        query: query,
        mode: mode,
        constraints: {
          risk_threshold: riskThreshold,
          module_constraints: {
            max_modules: maxModules
          },
          time_bounds: {
            start_date: startDate,
            end_date: endDate
          }
        }
      };
      
      const response = await fetch('/api/doe/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(requestBody)
      });
      
      const data = await response.json();
      
      if (data.status === 'success') {
        result = data.result;
      } else {
        error = data.error || 'Analysis failed';
      }
      
    } catch (e) {
      error = `Request failed: ${e.message}`;
    } finally {
      loading = false;
    }
  }
  
  /**
   * Format execution time
   */
  function formatTime(seconds) {
    return `${seconds.toFixed(2)}s`;
  }
  
  /**
   * Format score as percentage
   */
  function formatScore(score) {
    return `${(score * 100).toFixed(1)}%`;
  }
</script>

<div class="doe-analysis-container">
  <div class="header">
    <h1>DOE Analysis</h1>
    <p class="subtitle">Directive-Orchestrative-Executive Workflow</p>
  </div>
  
  <!-- Query Input -->
  <div class="query-section">
    <label for="query">Analysis Query</label>
    <textarea
      id="query"
      bind:value={query}
      placeholder="Enter your investigation query..."
      rows="4"
      disabled={loading}
    ></textarea>
    
    <div class="mode-selector">
      <label>
        <input type="radio" bind:group={mode} value="minimal" disabled={loading} />
        Minimal (Fast)
      </label>
      <label>
        <input type="radio" bind:group={mode} value="standard" disabled={loading} />
        Standard
      </label>
      <label>
        <input type="radio" bind:group={mode} value="full" disabled={loading} />
        Full Analysis
      </label>
    </div>
    
    <!-- Advanced Settings -->
    <button 
      class="toggle-advanced" 
      on:click={() => showAdvanced = !showAdvanced}
      disabled={loading}
    >
      {showAdvanced ? '▼' : '▶'} Advanced Settings
    </button>
    
    {#if showAdvanced}
      <div class="advanced-settings">
        <div class="setting">
          <label for="risk">Risk Threshold: {riskThreshold}</label>
          <input 
            type="range" 
            id="risk" 
            bind:value={riskThreshold} 
            min="0.05" 
            max="0.30" 
            step="0.05"
            disabled={loading}
          />
        </div>
        
        <div class="setting">
          <label for="maxMod">Max Modules: {maxModules}</label>
          <input 
            type="range" 
            id="maxMod" 
            bind:value={maxModules} 
            min="5" 
            max="50" 
            step="5"
            disabled={loading}
          />
        </div>
        
        <div class="setting">
          <label for="startDate">Start Date</label>
          <input type="date" id="startDate" bind:value={startDate} disabled={loading} />
        </div>
        
        <div class="setting">
          <label for="endDate">End Date</label>
          <input type="date" id="endDate" bind:value={endDate} disabled={loading} />
        </div>
      </div>
    {/if}
    
    <button 
      class="run-button" 
      on:click={runAnalysis}
      disabled={loading || !query.trim()}
    >
      {loading ? 'Analyzing...' : 'Run DOE Analysis'}
    </button>
  </div>
  
  <!-- Error Display -->
  {#if error}
    <div class="error-box">
      <strong>Error:</strong> {error}
    </div>
  {/if}
  
  <!-- Results Display -->
  {#if result && result.status === 'success'}
    <div class="results-container">
      
      <!-- Executive Summary -->
      <div class="result-section summary">
        <h2>Executive Summary</h2>
        <div class="summary-grid">
          <div class="metric">
            <span class="label">Final Score</span>
            <span class="value score">{formatScore(result.doe_output.final_score)}</span>
          </div>
          <div class="metric">
            <span class="label">Execution Time</span>
            <span class="value">{formatTime(result.total_analysis_time_sec)}</span>
          </div>
          <div class="metric">
            <span class="label">Modules Executed</span>
            <span class="value">{result.doe_output.execution_summary.modules_executed}</span>
          </div>
          <div class="metric">
            <span class="label">Failsafe Status</span>
            <span class="value {result.doe_output.execution_summary.failsafe_triggered ? 'warning' : 'ok'}">
              {result.doe_output.execution_summary.failsafe_triggered ? 'Triggered' : 'Normal'}
            </span>
          </div>
        </div>
      </div>
      
      <!-- Directive Breakdown -->
      <div class="result-section">
        <h3>Directive Layer</h3>
        <p><strong>Mission Intent:</strong> {result.directive_summary.mission_intent}</p>
        <p><strong>Modules Selected:</strong> {result.directive_summary.modules_selected.join(', ')}</p>
        <p><strong>Ambiguity Score:</strong> {formatScore(result.directive_summary.ambiguity_score)}</p>
      </div>
      
      <!-- Bias Profile -->
      <div class="result-section">
        <h3>Bias Profile</h3>
        <div class="bias-heatmap">
          <div class="bias-metric">
            <span>Overall Bias:</span>
            <div class="progress-bar">
              <div 
                class="progress" 
                style="width: {result.doe_output.bias_profile.overall_bias_score * 100}%"
              ></div>
            </div>
            <span>{formatScore(result.doe_output.bias_profile.overall_bias_score)}</span>
          </div>
          <div class="bias-metric">
            <span>Bias Spread:</span>
            <div class="progress-bar">
              <div 
                class="progress {result.doe_output.bias_profile.bias_spread > 0.22 ? 'warning' : ''}" 
                style="width: {result.doe_output.bias_profile.bias_spread * 100}%"
              ></div>
            </div>
            <span>{formatScore(result.doe_output.bias_profile.bias_spread)}</span>
          </div>
        </div>
        
        {#if result.doe_output.bias_profile.politigon_axes}
          <div class="politigon-axes">
            <h4>Politigon Axes</h4>
            {#each Object.entries(result.doe_output.bias_profile.politigon_axes) as [axis, value]}
              <div class="axis-item">
                <span>{axis.replace(/_/g, ' ').toUpperCase()}:</span>
                <span>{value.toFixed(2)}</span>
              </div>
            {/each}
          </div>
        {/if}
      </div>
      
      <!-- Contradiction Map -->
      <div class="result-section">
        <h3>Contradiction Analysis</h3>
        <p><strong>Contradiction Rate:</strong> 
          <span class="{result.doe_output.contradiction_map.contradiction_rate > 0.18 ? 'warning' : 'ok'}">
            {formatScore(result.doe_output.contradiction_map.contradiction_rate)}
          </span>
        </p>
        <p><strong>Contradictions Detected:</strong> {result.doe_output.contradiction_map.detected_contradictions.length}</p>
        
        {#if result.doe_output.contradiction_map.detected_contradictions.length > 0}
          <div class="contradictions-list">
            {#each result.doe_output.contradiction_map.detected_contradictions as contradiction}
              <div class="contradiction-item">
                <div class="statement">
                  <strong>Statement A:</strong> {contradiction.statement_a}
                </div>
                <div class="statement">
                  <strong>Statement B:</strong> {contradiction.statement_b}
                </div>
                <div class="score">
                  Contradiction Score: {formatScore(contradiction.contradiction_score)}
                </div>
              </div>
            {/each}
          </div>
        {/if}
      </div>
      
      <!-- Audit Trail -->
      <div class="result-section">
        <h3>Audit Trail</h3>
        <p><strong>Reference:</strong> <code>{result.doe_output.audit_trail_ref}</code></p>
        <p><strong>Timestamp:</strong> {result.timestamp}</p>
      </div>
      
    </div>
  {/if}
</div>

<style>
  .doe-analysis-container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 2rem;
  }
  
  .header {
    text-align: center;
    margin-bottom: 2rem;
  }
  
  .header h1 {
    font-size: 2.5rem;
    margin-bottom: 0.5rem;
  }
  
  .subtitle {
    color: #666;
    font-size: 1.1rem;
  }
  
  .query-section {
    background: #f5f5f5;
    padding: 1.5rem;
    border-radius: 8px;
    margin-bottom: 2rem;
  }
  
  label {
    display: block;
    font-weight: bold;
    margin-bottom: 0.5rem;
  }
  
  textarea {
    width: 100%;
    padding: 0.75rem;
    border: 1px solid #ccc;
    border-radius: 4px;
    font-family: inherit;
    font-size: 1rem;
    resize: vertical;
  }
  
  .mode-selector {
    display: flex;
    gap: 1rem;
    margin: 1rem 0;
  }
  
  .mode-selector label {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-weight: normal;
  }
  
  .toggle-advanced {
    background: none;
    border: none;
    color: #0066cc;
    cursor: pointer;
    padding: 0.5rem 0;
    font-size: 1rem;
  }
  
  .advanced-settings {
    background: white;
    padding: 1rem;
    border-radius: 4px;
    margin-top: 1rem;
  }
  
  .setting {
    margin-bottom: 1rem;
  }
  
  .setting input[type="range"] {
    width: 100%;
  }
  
  .run-button {
    width: 100%;
    padding: 1rem;
    background: #0066cc;
    color: white;
    border: none;
    border-radius: 4px;
    font-size: 1.1rem;
    font-weight: bold;
    cursor: pointer;
    margin-top: 1rem;
  }
  
  .run-button:disabled {
    background: #ccc;
    cursor: not-allowed;
  }
  
  .error-box {
    background: #ffebee;
    border: 1px solid #f44336;
    color: #c62828;
    padding: 1rem;
    border-radius: 4px;
    margin-bottom: 1rem;
  }
  
  .results-container {
    margin-top: 2rem;
  }
  
  .result-section {
    background: white;
    border: 1px solid #ddd;
    border-radius: 8px;
    padding: 1.5rem;
    margin-bottom: 1rem;
  }
  
  .result-section.summary {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
  }
  
  .summary-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 1rem;
    margin-top: 1rem;
  }
  
  .metric {
    display: flex;
    flex-direction: column;
    align-items: center;
  }
  
  .metric .label {
    font-size: 0.9rem;
    opacity: 0.9;
    margin-bottom: 0.5rem;
  }
  
  .metric .value {
    font-size: 2rem;
    font-weight: bold;
  }
  
  .metric .value.score {
    font-size: 2.5rem;
  }
  
  .metric .value.warning {
    color: #ffeb3b;
  }
  
  .metric .value.ok {
    color: #4caf50;
  }
  
  .bias-heatmap {
    margin-top: 1rem;
  }
  
  .bias-metric {
    display: grid;
    grid-template-columns: 150px 1fr 80px;
    align-items: center;
    gap: 1rem;
    margin-bottom: 0.5rem;
  }
  
  .progress-bar {
    background: #e0e0e0;
    height: 20px;
    border-radius: 10px;
    overflow: hidden;
  }
  
  .progress {
    background: #4caf50;
    height: 100%;
    transition: width 0.3s;
  }
  
  .progress.warning {
    background: #ff9800;
  }
  
  .politigon-axes {
    margin-top: 1rem;
    padding: 1rem;
    background: #f5f5f5;
    border-radius: 4px;
  }
  
  .axis-item {
    display: flex;
    justify-content: space-between;
    padding: 0.5rem 0;
    border-bottom: 1px solid #ddd;
  }
  
  .axis-item:last-child {
    border-bottom: none;
  }
  
  .contradictions-list {
    margin-top: 1rem;
  }
  
  .contradiction-item {
    background: #fff3e0;
    border-left: 4px solid #ff9800;
    padding: 1rem;
    margin-bottom: 0.5rem;
    border-radius: 4px;
  }
  
  .statement {
    margin-bottom: 0.5rem;
  }
  
  .score {
    font-weight: bold;
    color: #ff6f00;
  }
  
  code {
    background: #f5f5f5;
    padding: 0.25rem 0.5rem;
    border-radius: 3px;
    font-family: 'Courier New', monospace;
  }
  
  .warning {
    color: #ff9800;
  }
  
  .ok {
    color: #4caf50;
  }
</style>
