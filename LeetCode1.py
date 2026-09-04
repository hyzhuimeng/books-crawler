def twoSum(nums:list[int],target:int):
    hashtable={}
    for i,num in enumerate(nums):
        if (target-num) in hashtable:
            return(hashtable[target-num],i)
        else:
            hashtable[num]=i


print(twoSum([2,3,4,5,6],7))