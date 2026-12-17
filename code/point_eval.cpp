// Independent exact rational-point evaluator for A_{N,T}(a/b).
// v_i = b^D * b_i(a/b) (D = max closure degree); one round multiplies by b:
// w_i = sum_j (c0*b + c1*a) v_j, i.e. b * (M(a/b) v)_i. Signs are unaffected.
#include <gmpxx.h>
#include <fstream>
#include <iostream>
#include <vector>
#include <string>
int main(int argc,char**argv){
  if(argc!=6){std::cerr<<"usage: transfer a b T out\n";return 2;}
  std::ifstream in(argv[1]); long a=std::stol(argv[2]), b=std::stol(argv[3]); int T=std::stoi(argv[4]);
  if(b<=0){std::cerr<<"b must be positive\n";return 3;}
  int s,init; in>>s>>init; if(!in||s<=0||init<0||init>=s){std::cerr<<"bad header\n";return 3;}
  std::vector<std::vector<int>> J(s); std::vector<std::vector<long>> C(s); std::vector<std::vector<mpz_class>> B(s);
  int D=0;
  for(int i=0;i<s;i++){int n,d; in>>n>>d; if(!in||n<0||d<1){std::cerr<<"bad row\n";return 3;}
    for(int k=0;k<n;k++){int j; long c0,c1; in>>j>>c0>>c1; if(!in||j<0||j>=s){std::cerr<<"bad entry\n";return 3;}
      J[i].push_back(j); C[i].push_back(c0*b+c1*a);}
    B[i].resize(d); for(auto&x:B[i]) in>>x; if(!in){std::cerr<<"bad closure\n";return 3;} if(d-1>D) D=d-1;}
  std::vector<mpz_class> v(s), w(s);
  for(int i=0;i<s;i++){ // homogeneous closure value: sum_k B_k a^k b^(D-k)
    mpz_class acc=0; int d=B[i].size();
    mpz_class ap=1;
    for(int k=0;k<d;k++){ mpz_class bp; mpz_ui_pow_ui(bp.get_mpz_t(), b, D-k); acc += B[i][k]*ap*bp; ap*=a; }
    v[i]=acc;}
  int first = (sgn(v[init])<0)?0:-1;
  for(int t=1;t<=T;t++){
    for(int i=0;i<s;i++){ mpz_class acc=0; for(size_t k=0;k<J[i].size();k++){ long c=C[i][k];
        if(c>0) mpz_addmul_ui(acc.get_mpz_t(), v[J[i][k]].get_mpz_t(), c);
        else if(c<0) mpz_submul_ui(acc.get_mpz_t(), v[J[i][k]].get_mpz_t(), -c);} w[i]=acc; }
    v.swap(w);
    if(first<0 && sgn(v[init])<0) first=t;
    if(t%100==0) std::cerr<<"t="<<t<<" first="<<first<<"\n";
  }
  std::ofstream out(argv[5]); out<<a<<" "<<b<<" "<<T<<" "<<D<<" "<<first<<"\n"<<v[init]<<"\n";
  return out?0:4;
}
