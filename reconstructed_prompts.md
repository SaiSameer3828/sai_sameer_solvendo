# Reconstructed prompt examples

These 30 prompts are retrospective examples written in simple English. They are not a verbatim record of prompts actually sent. The available conversation record is in [prompt_history.md](prompt_history.md).

1. go through this folder and pdf. explain problem a in simple words and tell me what i need to build and submit. dont start problem b now
2. can we use vector embeddings to find the same companies? will that work without internet and within 90 seconds on one cpu core?
3. first load both files and check missing values and spelling mistakes. clean the names and dates but keep the original data and record ids
4. dont compare every row with every other row. find a small set of possible matches for each company. check how many correct matches we are missing
5. now do the matching and evaluation steps. use the sample answers to measure it but dont hardcode them. one company can have more than one match
6. run the complete program on linux with one cpu core and check the time. create the output files and run.sh in the format they asked
7. we have some time left before 90 seconds. try 10 experiments to improve the results. keep the old version if the new one is not better
8. dont overfit to the 2500 sample records. they will test on hidden data too. a higher sample score alone doesnt mean our solution is better
9. stop the experiments and keep the verified version. we will move to problem b next
10. now start problem b. read all 30 claims and check each one using official sources. check what was true on the date given in the file
11. be careful with similar terms like signed and ratified. if you cannot verify a claim from public sources, explain what is missing instead of guessing
12. give each answer a verdict, confidence, source and short reason. keep the confidence honest and create the files in their required format
13. put both final problems in separate folders in my github repo. include the actual prompt history, check all the required files and make one zip so i can submit both
14. check what each column means before using it. can we use registry_ref to match companies or is it different in both files?
15. some dates only have a year and some dates can be read in two ways. handle that without assuming the wrong date
16. if the company name is missing, can the city, address and date help us find possible matches?
17. dont match two companies just because both names have words like steel or trading. check the other details too
18. show me a few wrong matches and missed matches from the development data. explain why our program got them wrong
19. split the sample properly for training and validation. keep all matches for the same a record in the same split
20. when checking the score, dont count predictions outside the sample as wrong. we dont know their correct answers
21. check precision and recall separately. i want to understand if we are missing companies or adding wrong matches
22. measure the full runtime including reading the files and writing the output. not just the matching part
23. make sure the final program works without the sample answer file. that file should only be needed for training and checking our results
24. write simple setup instructions so someone else can run this on linux without asking me for help
25. for problem b, open the original official document. dont decide the answer only from a search result or news headline
26. if a claim has a correct date but gives the wrong source or says the wrong article contains it, check the full statement carefully
27. some claims mention private meetings and internal reports. explain what we could check and what we could not check
28. how are we calculating the expected brier score? explain the calculation and dont present it as our actual score
29. check that all 30 claim ids are included once. make sure the json field names match the format checker
30. before pushing, check that the zip and github repo have the same final files. leave out temporary files and experiments that we didnt use
