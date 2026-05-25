"""
Visualize benchmark results:
1. Runtime comparison (showing timeouts for original)
2. Speedup factor (only for instances where both completed)
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 6)
plt.rcParams['font.size'] = 10

def load_results(csv_file='benchmark_results.csv'):
    """Load benchmark results"""
    df = pd.read_csv(csv_file)
    return df

def plot_runtime_comparison(df, timeout=500):
    """
    Plot runtime comparison for ALL instances.
    Show 'TIMEOUT' for original when it timed out, but still show improved time.
    """
    # Sort by improved time for better visualization
    df_sorted = df.sort_values('improved_time').copy()
    
    fig, ax = plt.subplots(figsize=(16, 8))
    
    instances = df_sorted['instance']
    x = np.arange(len(instances))
    width = 0.35
    
    # Prepare data
    original_times = []
    improved_times = df_sorted['improved_time'].tolist()
    
    for _, row in df_sorted.iterrows():
        if pd.isna(row['original_time']):
            original_times.append(timeout)  # Use timeout value for visualization
        else:
            original_times.append(row['original_time'])
    
    # Create bars
    bars1 = ax.bar(x - width/2, original_times, width, label='Original Algorithm',
                   color='#e74c3c', alpha=0.9, edgecolor='black', linewidth=1.5)
    bars2 = ax.bar(x + width/2, improved_times, width, label='Enhanced Algorithm',
                   color='#2ecc71', alpha=0.9, edgecolor='black', linewidth=1.5)
    
    # Add value labels on bars
    for i, (bar, orig_time, row) in enumerate(zip(bars1, original_times, df_sorted.iterrows())):
        height = bar.get_height()
        if pd.isna(row[1]['original_time']):
            # Timed out
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    'TIMEOUT', ha='center', va='bottom', 
                    fontsize=8, fontweight='bold', color='darkred', rotation=0)
        else:
            # Completed
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{orig_time:.1f}s', ha='center', va='bottom', 
                    fontsize=8, fontweight='normal')
    
    for i, (bar, imp_time) in enumerate(zip(bars2, improved_times)):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{imp_time:.1f}s', ha='center', va='bottom', 
                fontsize=8, fontweight='normal')
    
    # Add horizontal line at timeout
    ax.axhline(y=timeout, color='red', linestyle='--', linewidth=2, 
               label=f'Timeout ({timeout}s)', alpha=0.5)
    
    ax.set_xlabel('Graph Instance', fontsize=13, fontweight='bold')
    ax.set_ylabel('Runtime (seconds)', fontsize=13, fontweight='bold')
    ax.set_title('Runtime Comparison: Original vs Enhanced Algorithm\n(Red bars at timeout indicate original algorithm failed to complete)', 
                 fontsize=15, fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(instances, rotation=45, ha='right')
    ax.legend(loc='upper left', fontsize=11)
    ax.grid(axis='y', alpha=0.3)
    
    # Set y-axis limit slightly above timeout for better visibility
    ax.set_ylim(0, timeout * 1.1)
    
    plt.tight_layout()
    plt.savefig('runtime_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: runtime_comparison.png")
    plt.close()

def plot_speedup_factor(df):
    """
    Plot speedup factor ONLY for instances where both algorithms completed.
    """
    # Filter: only instances where both completed
    both_completed = df[(df['original_time'].notna()) & 
                        (df['improved_time'].notna()) & 
                        (df['speedup'].notna())].copy()
    
    if both_completed.empty:
        print("⚠ No instances found where both algorithms completed")
        return
    
    # Sort by speedup (descending)
    both_completed = both_completed.sort_values('speedup', ascending=False)
    
    fig, ax = plt.subplots(figsize=(14, 7))
    
    instances = both_completed['instance']
    speedups = both_completed['speedup']
    
    # Color code: green for speedup > 1, red for slowdown < 1
    colors = ['#2ecc71' if s >= 1 else '#e74c3c' for s in speedups]
    
    # Create bar plot
    bars = ax.bar(range(len(instances)), speedups, color=colors, 
                   alpha=0.8, edgecolor='black', linewidth=1.2)
    
    # Add value labels on bars
    for i, (bar, speedup) in enumerate(zip(bars, speedups)):
        height = bar.get_height()
        label = f'{speedup:.1f}×'
        
        # Position label based on bar height
        if speedup >= 1:
            va = 'bottom'
            y_pos = height
        else:
            va = 'top'
            y_pos = height
            
        ax.text(bar.get_x() + bar.get_width()/2., y_pos,
                label, ha='center', va=va, 
                fontsize=9, fontweight='bold')
    
    # Add horizontal line at 1x (no speedup/slowdown)
    ax.axhline(y=1, color='gray', linestyle='--', linewidth=2, 
               label='No speedup (1×)', alpha=0.7)
    
    ax.set_xlabel('Graph Instance', fontsize=13, fontweight='bold')
    ax.set_ylabel('Speedup Factor (×)', fontsize=13, fontweight='bold')
    ax.set_title('Speedup Factor: Enhanced vs Original Algorithm\n(Only instances where both algorithms completed)', 
                 fontsize=15, fontweight='bold', pad=20)
    ax.set_xticks(range(len(instances)))
    ax.set_xticklabels(instances, rotation=45, ha='right')
    ax.legend(loc='upper right', fontsize=11)
    ax.grid(axis='y', alpha=0.3)
    
    # Use log scale if there's large variation
    if len(speedups) > 0:
        max_speedup = speedups.max()
        min_speedup = speedups.min()
        if min_speedup > 0 and max_speedup / min_speedup > 100:
            ax.set_yscale('log')
            ax.set_ylabel('Speedup Factor (× - log scale)', fontsize=13, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('speedup_factor.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: speedup_factor.png")
    plt.close()

def print_summary(df):
    """Print summary statistics"""
    print("\n" + "="*80)
    print("VISUALIZATION SUMMARY")
    print("="*80)
    
    # Count categories
    total = len(df)
    both_solved = df[(df['original_time'].notna()) & (df['improved_time'].notna())]
    enhanced_only = df[df['original_time'].isna() & df['improved_time'].notna()]
    both_timeout = df[df['original_time'].isna() & df['improved_time'].isna()]
    
    print(f"\nTotal instances: {total}")
    print(f"  ├─ Both algorithms completed: {len(both_solved)}")
    print(f"  ├─ Only enhanced completed: {len(enhanced_only)}")
    print(f"  └─ Both timed out: {len(both_timeout)}")
    
    if not both_solved.empty:
        print(f"\n--- Performance Statistics (both completed) ---")
        print(f"  Average speedup: {both_solved['speedup'].mean():.2f}×")
        print(f"  Median speedup:  {both_solved['speedup'].median():.2f}×")
        print(f"  Max speedup:     {both_solved['speedup'].max():.2f}×")
        print(f"  Min speedup:     {both_solved['speedup'].min():.2f}×")
        
        # Count improvements vs regressions
        improvements = len(both_solved[both_solved['speedup'] > 1])
        regressions = len(both_solved[both_solved['speedup'] < 1])
        print(f"  Improvements:    {improvements}/{len(both_solved)}")
        print(f"  Regressions:     {regressions}/{len(both_solved)}")
    
    if not enhanced_only.empty:
        print(f"\n--- Instances solved ONLY by enhanced ---")
        for _, row in enhanced_only.iterrows():
            clique_info = f"(size: {int(row['improved_size'])})" if pd.notna(row['improved_size']) else ""
            print(f"  • {row['instance']:<25} {row['improved_time']:>8.2f}s {clique_info}")
    
    print("\n" + "="*80 + "\n")

def main():
    """Generate all visualizations"""
    print("\n" + "="*80)
    print("GENERATING VISUALIZATIONS")
    print("="*80)
    
    # Load data
    try:
        df = load_results()
        print(f"✓ Loaded {len(df)} instances from benchmark_enhanced_results.csv\n")
    except FileNotFoundError:
        print("✗ Error: benchmark_enhanced_results.csv not found!")
        print("  Run benchmark.py first to generate results")
        return
    
    # Print summary
    print_summary(df)
    
    # Determine timeout from data (check if there's a consistent timeout value)
    timeout = 500  # Default
    if df['original_time'].notna().any():
        max_time = df['original_time'].max()
        if max_time and max_time < timeout:
            timeout = int(max_time * 1.2)  # Use 120% of max time as display limit
    
    # Generate plots
    print("Generating graphs...")
    plot_runtime_comparison(df, timeout=timeout)
    plot_speedup_factor(df)
    
    print("\n" + "="*80)
    print("✓ All visualizations generated successfully!")
    print("="*80)
    print("\nGenerated files:")
    print("  1. runtime_comparison.png    - Runtime comparison (all instances)")
    print("  2. speedup_factor.png        - Speedup factor (both completed only)")
    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    main()