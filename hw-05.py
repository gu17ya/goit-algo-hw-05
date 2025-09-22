# hw-05.py
import timeit
import requests

# Boyer-Moore Algorithm
def boyer_moore(text, pattern):
    def bad_character_heuristic(pattern):
        bad_char = [-1] * 256
        for i in range(len(pattern)):
            bad_char[ord(pattern[i])] = i
        return bad_char

    m, n = len(pattern), len(text)
    bad_char = bad_character_heuristic(pattern)
    s = 0
    while s <= n - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[s + j]:
            j -= 1
        if j < 0:
            return s
        else:
            s += max(1, j - bad_char[ord(text[s + j])])
    return -1

# KMP Algorithm
def kmp_search(text, pattern):
    def compute_lps(pattern):
        lps = [0] * len(pattern)
        length = 0
        i = 1
        while i < len(pattern):
            if pattern[i] == pattern[length]:
                length += 1
                lps[i] = length
                i += 1
            else:
                if length != 0:
                    length = lps[length - 1]
                else:
                    lps[i] = 0
                    i += 1
        return lps

    m, n = len(pattern), len(text)
    lps = compute_lps(pattern)
    i = j = 0
    while i < n:
        if pattern[j] == text[i]:
            i += 1
            j += 1
        if j == m:
            return i - j
        elif i < n and pattern[j] != text[i]:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1
    return -1

# Rabin-Karp Algorithm
def rabin_karp(text, pattern):
    d = 256
    q = 101
    m, n = len(pattern), len(text)
    h = 1
    for i in range(m - 1):
        h = (h * d) % q
    p = t = 0
    for i in range(m):
        p = (d * p + ord(pattern[i])) % q
        t = (d * t + ord(text[i])) % q
    for i in range(n - m + 1):
        if p == t:
            for j in range(m):
                if text[i + j] != pattern[j]:
                    break
            else:
                return i
        if i < n - m:
            t = (d * (t - ord(text[i]) * h) + ord(text[i + m])) % q
            if t < 0:
                t += q
    return -1

# Download file from Google Drive
def download_gdrive_file(file_id):
    url = f"https://drive.google.com/uc?export=download&id={file_id}"
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()  # Check for HTTP errors
        # Decode content with UTF-8
        content = response.content.decode('utf-8')
        return content
    except requests.exceptions.RequestException as e:
        print(f"Error downloading file with ID {file_id}: {e}")
        return ""
    except UnicodeDecodeError:
        print(f"Error: Unable to decode file with ID {file_id} with UTF-8 encoding.")
        return ""

# Time measurement function
def measure_time(algorithm, text, pattern, iterations=1000):
    setup = f'''
from main import {algorithm.name}
text = """{text}"""
pattern = """{pattern}"""
'''
    stmt = f'{algorithm.name}(text, pattern)'
    return timeit.timeit(stmt=stmt, setup=setup, number=iterations) / iterations

# Main execution
def main():
    # Google Drive file IDs
    file_ids = {
        'Article 1': '18_R5vEQ3eDuy2VdV3K5Lu-R-B-adxXZh',
        'Article 2': '18BfXyQcmuinEI_8KDSnQm4bLx6yIFS_w'
    }
    
    # Download texts
    texts = {}
    for article, file_id in file_ids.items():
        texts[article] = download_gdrive_file(file_id)
        if not texts[article]:
            print(f"Failed to load {article}. Exiting.")
            return
    
    # Patterns
    existing_pattern = "алгоритми"
    nonexistent_pattern = "вигаданийпідрядок"
    
    # Algorithms
    algorithms = [boyer_moore, kmp_search, rabin_karp]
    
    # Results storage
    results = {
        'Article 1': {'existing': {}, 'nonexistent': {}},
        'Article 2': {'existing': {}, 'nonexistent': {}}
    }
    
    # Measure times
    for algo in algorithms:
        for article, text in texts.items():
            results[article]['existing'][algo.name] = measure_time(algo, text, existing_pattern)
            results[article]['nonexistent'][algo.name] = measure_time(algo, text, nonexistent_pattern)
    
    # Print results
    print("\nExecution Times (seconds per iteration, averaged over 1000 runs):\n")
    for article in results:
        print(f"{article}:")
        for pattern_type in results[article]:
            print(f"  {pattern_type.capitalize()} pattern ('{existing_pattern if pattern_type == 'existing' else nonexistent_pattern}'):")
            for algo_name, time in results[article][pattern_type].items():
                print(f"    {algo_name}: {time:.6f} seconds")
    
    # Determine fastest algorithms
    for article in results:
        for pattern_type in results[article]:
            fastest_algo = min(results[article][pattern_type], key=results[article][pattern_type].get)
            print(f"\nFastest algorithm for {article} ({pattern_type}): {fastest_algo} ({results[article][pattern_type][fastest_algo]:.6f} seconds)")
    
    # Overall fastest (average across all cases)
    all_times = {}
    for algo in algorithms:
        algo_name = algo.name
        total_time = sum(results[article][pt][algo_name] for article in results for pt in results[article])
        all_times[algo_name] = total_time / 4  # Average over 4 cases (2 articles x 2 patterns)
    overall_fastest = min(all_times, key=all_times.get)
    print(f"\nOverall fastest algorithm: {overall_fastest} (average time: {all_times[overall_fastest]:.6f} seconds)")

if name == "main":
    main()