#include<stdio.h>
#include<stdlib.h>
#include<unistd.h>

int main(){
    printf("this is parent PID: %d\n ",(int)getpid());

int rc = fork();

if(rc == 0){

    printf("child is running : %d \n",rc);
}
else if(rc > 0){
    sleep(2);
    printf("parent is running : %d \n",rc);
    
}
else {
    printf("know\n");
}

    return 0;
}