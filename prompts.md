1. go through this folder and the pdf, explain problem a in simple words and tell me what i need to build and submit. dont start problem b yet

2. before using the columns, check what each one actually means. can we use registry_ref to match companies or is it different in both files?

3. can we use vector embeddings to find the same companies? will that work without internet and within 90 seconds on one cpu core?

4. first load both files and check missing values and spelling mistakes. clean the company names and dates, but keep the original values and record ids

5. some dates only have a year and some slash dates can be read two ways. handle those properly without guessing the wrong date

6. if the company name is missing or noisy, can city, address, and date still help us find possible matches?

7. dont match two companies just because both names have common words like steel or trading. check the rest of the details too

8. dont compare every row with every other row. generate a small set of possible matches for each company and check how many true matches we miss

9. split the sample properly into training and validation sets, and keep all matches for the same a record in the same split

10. now do the matching and evaluation steps. use sample_key to measure how we are doing, allow multiple matches per company, and dont count predictions outside the sample as wrong

11. check precision and recall separately so i can see if we are missing companies or adding wrong ones, and show me a few wrong and missed matches from dev data

12. measure the full runtime on linux with one cpu core including reading files and writing output. make sure inference works without sample_key, add run.sh, and write simple setup instructions

13. we still have some margin before the 90 second limit. try 10 experiments to see if we can improve the metrics, and keep the old version if nothing is clearly better

14. dont overfit to the 2500 sample records since they will test on hidden data too. a higher sample score alone doesnt mean the solution is better

15. stop the experiments and keep the verified version. we are ready to move to problem b now

16. start problem b. read all 30 claims and check each one against official sources for what was true on the as_of date

17. open the original official document for each claim instead of deciding only from search snippets or news headlines

18. watch out for traps like signed vs ratified, or claims that get the date right but cite the wrong source or article

19. some claims mention private meetings or internal reports that arent public. dont guess on those—explain what we could check and what is missing

20. give each answer a verdict, honest confidence, primary source, and short reason, and save everything in the required json format

21. how are we calculating the expected brier score? explain the math clearly and dont present it as our actual score

22. check that all 30 claim ids appear once and make sure every json field name passes the supplied format checker

23. before pushing, verify that the github repo and zip have the exact same final files, and leave out temporary files and unused experiments

24. put both final problems into separate folders in https://github.com/SaiSameer3828/sai_sameer_solvendo, include the prompt history, and build one zip so i can submit both
