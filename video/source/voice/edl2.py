# Edit list. label -> (recording, pieces). Recording A = Sai's lines, C = Allen's lines (the new voice).
# Recording B (Allen's lines read by Sai in a lower voice) is no longer used; its cuts are kept in EDL_B below.
# A piece is (start, end) in seconds; "x" after a time = exact cut inside continuous speech.
# Where a line was read more than once, this is the last full take.
EDL = {
    # ---- Sai (recording A) ----
    "intro_hey":         ("A", [(1.82, 3.04)]),
    "today":             ("A", [(3.53, 6.99)]),
    "by_end":            ("A", [(7.42, 9.15)]),
    "identify":          ("A", [(9.42, 11.69)]),
    "age2":              ("A", [(12.13, 16.05)]),
    "dynamite_hot100b":  ("A", [(24.36, 28.29)]),        # third try
    "geographers":       ("A", [(32.12, 34.30)]),        # after three false starts
    "hearth":            ("A", [(35.17, 39.05)]),
    "hallyu":            ("A", [(39.31, 45.96)]),
    "distance2":         ("A", [(51.08, 57.33)]),        # second try
    "relocation_def":    ("A", [(57.69, 60.36)]),
    "hierarchical_def":  ("A", [(72.44, 76.58)]),        # after six false starts; a breath follows
    "find_each":         ("A", [(77.05, 78.24)]),
    "type1":             ("A", [(80.13, 82.76)]),
    "koreatown2":        ("A", [(89.47, 94.86)]),        # second try; the next line starts right after
    "both_ways2":        ("A", [(107.98, 115.59)]),      # fifth try
    "real_seoul":        ("A", [(115.89, 118.54)]),
    "real_gate2":        ("A", [(121.45, 126.33)]),      # second try
    "real_la":           ("A", [(126.56, 129.61)]),
    "real_bakery":       ("A", [("130.10x", 133.50)]),      # starts after the breath
    "share_chain":       ("A", [(136.47, 139.59)]),      # second try
    "cupid2":            ("A", [(154.97, 163.94)]),      # fourth try
    "online":            ("A", [(164.15, 167.38)]),
    "type3":             ("A", [(169.71, 172.17)]),
    "companies":         ("A", [(172.52, 177.72)]),
    "kcon":              ("A", [(178.09, 183.08)]),         # ends before a false start of the next line
    "one_trend":         ("A", [(184.72, 186.92)]),
    "katseye2":          ("A", [(191.74, 197.52)]),      # second try
    "spot_stimulus2":    ("A", [(197.75, 200.55)]),
    "before_internet2":  ("A", [(221.89, 228.40)]),      # last of many tries
    "dynamite_24h2":     ("A", [(229.15, 232.86)]),
    "faster2":           ("A", [(233.14, 239.16)]),
    "one_in_ten2":       ("A", [(239.58, 241.53)]),
    "playlist2":         ("A", [(241.88, 244.55)]),
    "language2":         ("A", [(257.64, 266.47)]),      # last of many tries
    "signoff_sai":       ("A", [(266.74, 267.26)]),
    # ---- Allen (recording C: the new voice, kept as recorded) ----
    "al_welcome":         ("C", [(4.13, 7.70)]),
    "al_topics":          ("C", [(8.28, 13.53)]),
    "al_explain":         ("C", [(16.17, 18.74)]),
    "al_describe":        ("C", [(19.26, 22.26)]),
    "al_everywhere":      ("C", [(24.64, 29.20)]),
    "al_gangnam":         ("C", [(29.77, 36.54)]),
    "al_fans":            ("C", [(37.64, 43.29)]),
    "al_1992":            ("C", [(45.48, 53.91)]),
    "al_internet":        ("C", [(54.92, 62.57)]),
    "al_two_kinds":       ("C", [(64.64, 66.30)]),
    "al_expansion":       ("C", [(67.08, 73.57)]),
    "al_contagious_def":  ("C", [(74.70, 77.29)]),
    "al_stimulus_def":    ("C", [(78.51, 82.41)]),
    "al_seven_million":   ("C", [(85.09, 91.64)]),
    "al_spot_relocation": ("C", [(93.76, 97.07)]),
    "al_real_screens":    ("C", [(101.48, 106.62)]),
    "al_real_stream":     ("C", [(107.44, 111.37)]),
    "al_real_signs":      ("C", [(112.65, 115.23)]),
    "al_real_relocation": ("C", [(116.90, 120.90)]),
    "al_type2":           ("C", [(123.12, 126.77)]),
    "al_horse_dance":     ("C", [(139.49, 143.18)]),   # only the first sentence was read; it ends here
    "al_fans_helped":     ("C", [("150.86x", 156.19)]),   # starts after a breath
    "al_katy":            ("C", [(158.56, 165.48)]),
    "al_both":            ("C", [(166.00, "169.29x")]),   # ends before "stimulus" (the next heading)
    "al_type4":           ("C", [(170.86, 175.28)]),
    "al_started":         ("C", [(176.60, 182.88)]),
    "al_english":         ("C", [(184.11, 187.76)]),   # starts at "BTS" (the "and" before it is too quiet)
    "al_topic36":         ("C", [(193.62, 197.70)]),
    "al_same_time":       ("C", [(223.59, 229.89)]),   # third try
    "al_tsc":             ("C", [(237.56, 244.27)]),   # second try
    "al_farther":         ("C", [(262.15, 270.35)]),   # fourth try
    "al_convergence":     ("C", [(274.24, 284.47)]),
    "al_divergence":      ("C", [(295.94, 311.39)]),   # second try
    "al_sum_up":          ("C", [(314.37, 319.69)]),
    "al_culture_both":    ("C", [(320.08, 325.80)]),
    "al_thanks":          ("C", [(327.00, 329.07)]),
    "al_see_you":         ("C", [(330.08, 331.07)]),
}

# The earlier cuts of Allen's lines from recording B (Sai in a lower voice), kept for reference.
EDL_B = {
    "al_welcome":        ("B", [(6.01, 10.03)]),
    "al_topics":         ("B", [(10.33, 15.42)]),
    "al_explain":        ("B", [(15.90, 18.89)]),
    "al_describe":       ("B", [(19.44, 22.11)]),
    "al_everywhere":     ("B", [(22.76, 26.96)]),
    "al_gangnam":        ("B", [(72.88, 77.20)]),        # after the off-script part (0:27 to 1:12 is left out)
    "al_fans":           ("B", [(77.60, 82.23)]),
    "al_1992":           ("B", [("82.90x", 91.14)]),       # starts after the breath
    "al_internet":       ("B", [(101.70, 109.44)]),      # second try
    "al_two_kinds":      ("B", [(110.12, 111.96)]),
    "al_expansion":      ("B", [(112.79, 117.41)]),
    "al_contagious_def": ("B", [(118.07, 120.96)]),
    "al_stimulus_def":   ("B", [(121.76, 125.12)]),
    "al_seven_million":  ("B", [(125.54, 131.23)]),
    "al_spot_relocation": ("B", [(131.49, 134.71)]),
    "al_real_screens":   ("B", [(135.93, 140.15)]),
    "al_real_stream":    ("B", [("140.69x", 144.19)]),
    "al_real_signs":     ("B", [(144.69, 147.00)]),
    "al_real_relocation": ("B", [(147.23, 150.18)]),
    "al_type2":          ("B", [(152.37, 154.61)]),
    "al_horse_dance":    ("B", [(154.91, 161.83)]),
    "al_fans_helped":    ("B", [(162.19, 166.38)]),
    "al_katy":           ("B", [(173.73, 179.63)]),      # second try
    "al_both":           ("B", [("180.32x", 183.04)]),
    "al_type4":          ("B", [(193.05, 195.92)]),
    "al_started":        ("B", [(196.04, "201.86x")]),   # a mumbled "and" follows
    "al_english":        ("B", [("202.115x", 205.19)]),  # starts at "BTS"
    "al_topic36":        ("B", [(207.49, "210.565x")]),  # a false start of the next line follows with no pause
    "al_same_time":      ("B", [(212.50, 218.26)]),
    "al_tsc":            ("B", [(219.30, 225.45)]),
    "al_farther":        ("B", [(240.10, 244.76)]),      # third try
    "al_convergence":    ("B", [(249.55, 257.73)]),
    "al_divergence":     ("B", [(258.49, 269.27)]),
    "al_sum_up":         ("B", [(269.78, 273.91)]),
    "al_culture_both":   ("B", [(274.15, 278.82)]),
    "al_thanks":         ("B", [(279.23, 280.77)]),
    "al_see_you":        ("B", [(280.97, 281.75)]),
}
